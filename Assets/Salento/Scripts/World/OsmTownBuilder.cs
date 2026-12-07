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
    /// Costruisce un paese a partire dai dati reali di OpenStreetMap: pavimentazione urbana continua
    /// (niente terra rossa dentro l'abitato), marciapiedi, vie, piazze, parchi, binari, sagome vere degli edifici
    /// e arredo urbano salentino (lampioni, panchine, fioriere, dissuasori, tende delle botteghe, alberi).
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
            float radius = data.radius > 0 ? data.radius : town.radius;
            var center2 = new Vector2(center.x, center.z);

            // --- 1. pavimentazione urbana continua (copre cortili, marciapiedi, slarghi e vicoli: addio terra rossa in città)
            BuildUrbanGround(world, center, shift, radius, data, props, mats);

            // --- 2. piazze, parchi, parcheggi (superfici a terra sopra la pavimentazione urbana)
            var plazaAreas = new List<(string name, List<Vector3> pts)>();
            foreach (var area in data.areas)
            {
                var pts = ToPoints(area.points, center, shift);
                if (pts.Count < 3) continue;
                Material m = area.kind == "piazza" ? mats.Basolato
                    : area.kind == "parcheggio" ? mats.Asfalto : mats.Prato;
                float y = area.kind == "piazza" ? 0.076f : 0.068f;
                Flat(props.Get(m), pts, y);
                if (area.kind == "parco")
                    PlantTrees(world, pts, props, buildings, mats, rng);
                else if (area.kind == "piazza")
                    plazaAreas.Add((area.name ?? "", pts));
            }

            // --- 3. vie, marciapiedi e binari
            var mbBasolato = props.Get(mats.Basolato);
            var mbLastrico = props.Get(mats.Lastrico);
            foreach (var way in data.ways)
            {
                var pts = ToPoints(way.points, center, shift);
                if (pts.Count < 2) continue;
                if (way.kind == "rail")
                {
                    props.Get(mats.Pietrisco).AddRibbon(pts, 3.2f, 0.088f);
                    props.Get(mats.Ferro).AddRibbon(Offset(pts, 0.72f), 0.12f, 0.165f);
                    props.Get(mats.Ferro).AddRibbon(Offset(pts, -0.72f), 0.12f, 0.165f);
                    continue;
                }
                bool isPedestrian = way.kind == "pedestrian" || way.kind == "footway" || way.kind == "living_street";
                bool isTrack = way.kind == "track";
                if (!isPedestrian && !isTrack)
                {
                    // marciapiedi in pietra / lastrico sotto l'asfalto (+1.8 m per lato)
                    Vector3 mid = pts[pts.Count / 2];
                    bool historic = (new Vector2(mid.x, mid.z) - center2).magnitude < radius * 0.52f;
                    (historic ? mbBasolato : mbLastrico).AddRibbon(pts, way.width + 3.6f, 0.036f);
                }
                Material m = isPedestrian ? mats.Basolato
                    : isTrack ? mats.Sterrato : mats.Asfalto;
                float roadY = way.kind == "footway" ? 0.048f : isPedestrian ? 0.052f : 0.056f;
                props.Get(m).AddRibbon(pts, way.width, roadY);
            }

            // --- 4. edifici: le sagome che contengono un monumento con un modello 3D vengono saltate
            var prefabSpots = new List<Vector2>();
            foreach (var poi in world.Data.pois)
                if (world.HasLandmarkPrefab(poi.id) && world.TryGetPoi(poi.id, out var pp, out _))
                    prefabSpots.Add(new Vector2(pp.x, pp.z));

            var buildingPolys = new List<(Vector2 min, Vector2 max, List<Vector2> poly)>();
            var stili = mats.CaseStili;
            var tendeMats = new[] { mats.Tenda, mats.TendaVerde, mats.TendaBlu, mats.TendaOcra };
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
                float distNorm = (c2 - center2).magnitude / radius;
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
                        ExtrudeCornice(props.Get(mats.PietraLeccese), pts, h - 0.18f, 0.28f, 0.24f);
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
                    BuildSalentoBuilding(world, buildings, props, mats, tendeMats, pts, centroid, h, distNorm < 0.55f, stile, rng);
                }
            }

            // --- 5. arredo urbano lungo strade e piazze (lampioni, fioriere, panchine, cestini, dissuasori, alberi)
            PlaceUrbanDetails(world, data, center, shift, radius, buildingPolys, plazaAreas, props, buildings, mats, rng);
        }

        /// <summary>
        /// Pavimentazione urbana continua (basolato nel centro storico, lastrico nei quartieri esterni)
        /// su una griglia leggera attorno a strade ed edifici, così dentro i paesi non traspare la terra rossa
        /// delle campagne. Verifica i 4 angoli su terraferma per non invadere mai il mare nei paesi costieri.
        /// </summary>
        static void BuildUrbanGround(SalentoWorld world, Vector3 center, Vector2 shift, float radius,
            OsmTownData data, MeshBatcher props, SalentoMaterials mats)
        {
            const float Cell = 14f;
            float maxExtent = Mathf.Max(radius + 60f, 180f);
            int halfCells = Mathf.Min(90, Mathf.CeilToInt(maxExtent / Cell));
            int size = halfCells * 2 + 1;
            var raw = new bool[size * size];

            Action<float, float> mark = (wx, wz) =>
            {
                int gx = Mathf.FloorToInt((wx - center.x) / Cell) + halfCells;
                int gz = Mathf.FloorToInt((wz - center.z) / Cell) + halfCells;
                if (gx >= 0 && gx < size && gz >= 0 && gz < size)
                    raw[gz * size + gx] = true;
            };

            foreach (var b in data.buildings)
            {
                var pts = b.points;
                if (pts == null || pts.Count < 6) continue;
                float cx = 0f, cz = 0f;
                int n = pts.Count / 2;
                for (int i = 0; i < n; i++)
                {
                    float wx = center.x + pts[i * 2] + shift.x;
                    float wz = center.z + pts[i * 2 + 1] + shift.y;
                    mark(wx, wz);
                    cx += wx; cz += wz;
                }
                mark(cx / n, cz / n);
            }

            foreach (var w in data.ways)
            {
                if (w.kind == "track" || w.kind == "rail") continue;
                var pts = w.points;
                if (pts == null || pts.Count < 4) continue;
                for (int i = 0; i + 3 < pts.Count; i += 2)
                {
                    float ax = center.x + pts[i] + shift.x, az = center.z + pts[i + 1] + shift.y;
                    float bx = center.x + pts[i + 2] + shift.x, bz = center.z + pts[i + 3] + shift.y;
                    float seg = Mathf.Sqrt((bx - ax) * (bx - ax) + (bz - az) * (bz - az));
                    int steps = Mathf.Max(1, Mathf.CeilToInt(seg / Cell));
                    for (int s = 0; s <= steps; s++)
                    {
                        float t = (float)s / steps;
                        mark(Mathf.Lerp(ax, bx, t), Mathf.Lerp(az, bz, t));
                    }
                }
            }

            foreach (var a in data.areas)
            {
                if (a.kind != "piazza" && a.kind != "parcheggio") continue;
                var pts = a.points;
                if (pts == null) continue;
                for (int i = 0; i + 1 < pts.Count; i += 2)
                    mark(center.x + pts[i] + shift.x, center.z + pts[i + 1] + shift.y);
            }

            // dilatazione di 1 cella (copre slarghi, marciapiedi, cortili e piazze non poligonate come Piazza Alighieri)
            // usando un byte: 0 = vuoto, 1 = lastrico (esterno), 2 = basolato (centro storico)
            var cells = new byte[size * size];
            float histRadSq = (radius * 0.52f) * (radius * 0.52f);
            for (int gz = 0; gz < size; gz++)
            for (int gx = 0; gx < size; gx++)
            {
                bool hit = false;
                for (int dz = -1; dz <= 1 && !hit; dz++)
                {
                    int nz = gz + dz;
                    if (nz < 0 || nz >= size) continue;
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        int nx = gx + dx;
                        if (nx < 0 || nx >= size) continue;
                        if (raw[nz * size + nx]) { hit = true; break; }
                    }
                }
                if (!hit) continue;

                float x0 = center.x + (gx - halfCells) * Cell;
                float z0 = center.z + (gz - halfCells) * Cell;
                float x1 = x0 + Cell, z1 = z0 + Cell;
                float mx = x0 + Cell * 0.5f, mz = z0 + Cell * 0.5f;

                // sicurezza costa: tutti i vertici devono essere su terraferma
                if (!world.IsOnLand(new Vector3(mx, 0, mz))
                    || !world.IsOnLand(new Vector3(x0, 0, z0))
                    || !world.IsOnLand(new Vector3(x1, 0, z0))
                    || !world.IsOnLand(new Vector3(x1, 0, z1))
                    || !world.IsOnLand(new Vector3(x0, 0, z1)))
                    continue;

                float dSq = (mx - center.x) * (mx - center.x) + (mz - center.z) * (mz - center.z);
                cells[gz * size + gx] = dSq < histRadSq ? (byte)2 : (byte)1;
            }

            // unisce tratti contigui lungo X per minimizzare i triangoli; UV in coordinate mondo (zero cuciture)
            var mbHist = props.Get(mats.Basolato);
            var mbOuter = props.Get(mats.Lastrico);
            const float GroundY = 0.018f;
            const float UvScale = 0.16f;

            for (int gz = 0; gz < size; gz++)
            {
                int gx = 0;
                while (gx < size)
                {
                    byte kind = cells[gz * size + gx];
                    if (kind == 0) { gx++; continue; }
                    int start = gx;
                    while (gx < size && cells[gz * size + gx] == kind) gx++;

                    float x0 = center.x + (start - halfCells) * Cell;
                    float x1 = center.x + (gx - halfCells) * Cell;
                    float z0 = center.z + (gz - halfCells) * Cell;
                    float z1 = z0 + Cell;

                    var mb = kind == 2 ? mbHist : mbOuter;
                    mb.QuadUV(
                        new Vector3(x0, GroundY, z0),
                        new Vector3(x0, GroundY, z1),
                        new Vector3(x1, GroundY, z1),
                        new Vector3(x1, GroundY, z0),
                        x0 * UvScale, x1 * UvScale, z0 * UvScale, z1 * UvScale);
                }
            }
        }

        /// <summary>
        /// Edificio secondario salentino dettagliato: facciate texturizzate a campate intere (piano terra con zoccolo,
        /// portone ad arco e finestra ferrata; piani superiori con persiane verdi/legno e marcapiano), tetto a lastrico,
        /// cornicione in pietra leccese, parapetto ("pàramu"), balconi 3D con fioriere, tende di bottega e camini.
        /// </summary>
        static void BuildSalentoBuilding(SalentoWorld world, MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats,
            Material[] tendeMats, List<Vector3> footprint, Vector3 centroid, float height, bool historic,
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
            var mbPot = props.Get(mats.Terracotta);
            var mbLeaf = props.Get(mats.Pino);
            var mbFlower = props.Get(mats.Tenda);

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

                Vector3 dir = edge / len;
                Vector3 outward = Vector3.Cross(Vector3.up, dir).normalized;
                float yaw = Mathf.Atan2(outward.x, outward.z) * Mathf.Rad2Deg;
                Vector3 mid = (a + b) * 0.5f;

                // tenda parasole di bottega al piano terra su alcuni fronti principali
                if (len >= 4.8f && groundH >= 3.2f && rng.NextDouble() < (historic ? 0.25 : 0.12))
                {
                    Vector2 outCheck = new Vector2(mid.x + outward.x * 0.9f, mid.z + outward.z * 0.9f);
                    if (!world.IsInsidePoiClearance(outCheck, 1.5f))
                    {
                        float aw = Mathf.Min(3.4f, len * 0.48f);
                        const float ad = 1.25f;
                        var mbTenda = props.Get(tendeMats[rng.Next(tendeMats.Length)]);
                        // tettoia + mantovana frontale + 2 braccetti in ferro
                        mbTenda.AddBox(mid + outward * (ad * 0.5f) + Vector3.up * 2.62f, new Vector3(aw, 0.12f, ad), yaw);
                        mbTenda.AddBox(mid + outward * (ad - 0.04f) + Vector3.up * 2.34f, new Vector3(aw, 0.28f, 0.06f), yaw);
                        for (int s = -1; s <= 1; s += 2)
                            mbIron.AddBox(mid + dir * (s * (aw * 0.46f)) + outward * (ad * 0.45f) + Vector3.up * 2.52f,
                                new Vector3(0.04f, 0.04f, ad * 0.9f), yaw);
                    }
                }

                // vasi in terracotta ai lati del portone su fronti lunghi del centro storico
                if (historic && len >= 7.5f && rng.NextDouble() < 0.22)
                {
                    for (int s = -1; s <= 1; s += 2)
                    {
                        Vector3 potPos = mid + dir * (s * 1.65f) + outward * 0.38f;
                        if (world.IsInsidePoiClearance(new Vector2(potPos.x, potPos.z), 1f)) continue;
                        mbPot.AddCylinder(potPos, 0.20f, 0.42f, 7, 0.26f);
                        mbLeaf.AddCylinder(potPos + Vector3.up * 0.40f, 0.28f, 0.46f, 7, 0.14f);
                    }
                }

                // balcone 3D salentino al primo piano sui fronti principali (pietra leccese + mensole + ringhiera + fioriere)
                if (upperFloors >= 1 && len >= 5.2f && rng.NextDouble() < (historic ? 0.48 : 0.30))
                {
                    float bw = Mathf.Min(2.5f, len * 0.42f);
                    const float bd = 0.85f;
                    Vector3 balcBase = mid + outward * (bd * 0.5f) + Vector3.up * (FloorH - 0.14f);
                    mbStone.AddBox(balcBase, new Vector3(bw, 0.18f, bd), yaw);
                    for (int s = -1; s <= 1; s += 2)
                    {
                        Vector3 corbel = mid + dir * (s * bw * 0.34f) + outward * (bd * 0.36f) + Vector3.up * (FloorH - 0.46f);
                        mbStone.AddBox(corbel, new Vector3(0.18f, 0.34f, bd * 0.72f), yaw);
                    }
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

                    // fioriera con gerani sul balcone (~65%)
                    if (rng.NextDouble() < 0.65)
                    {
                        Vector3 fpos = mid + outward * (bd - 0.16f) + Vector3.up * railY;
                        mbPot.AddBox(fpos, new Vector3(bw * 0.56f, 0.18f, 0.18f), yaw);
                        mbLeaf.AddBox(fpos + Vector3.up * 0.18f, new Vector3(bw * 0.54f, 0.16f, 0.18f), yaw);
                        mbFlower.AddBox(fpos + Vector3.up * 0.32f, new Vector3(bw * 0.40f, 0.08f, 0.12f), yaw);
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

        /// <summary>
        /// Arredo urbano salentino: lampioni in ferro battuto, cestini, fioriere in pietra/terracotta,
        /// panchine in legno e pietra leccese, dissuasori nelle zone pedonali, alberi lungo i viali larghi
        /// e arredi perimetrali in tutte le piazze dei paesi.
        /// </summary>
        static void PlaceUrbanDetails(SalentoWorld world, OsmTownData data, Vector3 center, Vector2 shift, float radius,
            List<(Vector2 min, Vector2 max, List<Vector2> poly)> buildingPolys,
            List<(string name, List<Vector3> pts)> plazaAreas,
            MeshBatcher props, MeshBatcher solid, SalentoMaterials mats, System.Random rng)
        {
            var mbIron = props.Get(mats.Ferro);
            var mbLantern = props.Get(mats.Lanterna);
            var mbStone = props.Get(mats.PietraLeccese);
            var mbWood = props.Get(mats.Legno);
            var mbPot = props.Get(mats.Terracotta);
            var mbOlive = props.Get(mats.Ulivo);
            var mbPine = props.Get(mats.Pino);
            var mbTrunk = props.Get(mats.Tronco);

            var lamps = new List<Vector2>();
            var furniture = new List<Vector2>();
            var trees = new List<Vector2>();

            // segmenti delle carreggiate carrabili: evita di piazzare alberi/panchine/lampioni dentro un incrocio!
            var roadSegs = new List<(Vector2 a, Vector2 b, float halfW)>();
            foreach (var w in data.ways)
            {
                if (w.kind == "footway" || w.kind == "track" || w.kind == "rail") continue;
                var wpts = ToPoints(w.points, center, shift);
                float hw = w.width * 0.5f;
                for (int i = 0; i < wpts.Count - 1; i++)
                    roadSegs.Add((new Vector2(wpts[i].x, wpts[i].z), new Vector2(wpts[i + 1].x, wpts[i + 1].z), hw));
            }

            bool OnAnyRoad(Vector2 p, float extraMargin)
            {
                for (int i = 0; i < roadSegs.Count; i++)
                {
                    var s = roadSegs[i];
                    float lim = s.halfW + extraMargin;
                    float minX = Mathf.Min(s.a.x, s.b.x) - lim, maxX = Mathf.Max(s.a.x, s.b.x) + lim;
                    if (p.x < minX || p.x > maxX) continue;
                    float minY = Mathf.Min(s.a.y, s.b.y) - lim, maxY = Mathf.Max(s.a.y, s.b.y) + lim;
                    if (p.y < minY || p.y > maxY) continue;
                    Vector2 ab = s.b - s.a;
                    float lenSq = ab.sqrMagnitude;
                    float t = lenSq > 0.0001f ? Mathf.Clamp01(Vector2.Dot(p - s.a, ab) / lenSq) : 0f;
                    Vector2 proj = s.a + ab * t;
                    if ((p - proj).sqrMagnitude < lim * lim) return true;
                }
                return false;
            }

            bool TooClose(List<Vector2> list, Vector2 p, float minDistSq)
            {
                for (int k = 0; k < list.Count; k++)
                    if ((list[k] - p).sqrMagnitude < minDistSq) return true;
                return false;
            }

            void AddLamp(Vector3 p)
            {
                mbIron.AddCylinder(p, 0.13f, 0.65f, 5, 0.08f);
                mbIron.AddCylinder(p + Vector3.up * 0.65f, 0.065f, 3.55f, 5, 0.048f);
                mbIron.AddBox(p + Vector3.up * 4.58f, new Vector3(0.46f, 0.12f, 0.46f), 0f);
                mbLantern.AddBox(p + Vector3.up * 4.18f, new Vector3(0.34f, 0.40f, 0.34f), 0f);
            }

            void AddTrashBin(Vector3 p)
            {
                mbIron.AddCylinder(p, 0.19f, 0.78f, 6, 0.21f);
            }

            void AddPlanter(Vector3 p, float yaw, bool terracotta)
            {
                if (terracotta)
                {
                    mbPot.AddCylinder(p, 0.30f, 0.52f, 6, 0.40f);
                    mbOlive.AddCylinder(p + Vector3.up * 0.48f, 0.46f, 0.68f, 6, 0.18f);
                }
                else
                {
                    mbStone.AddBox(p, new Vector3(0.95f, 0.46f, 0.62f), yaw);
                    mbPine.AddBox(p + Vector3.up * 0.44f, new Vector3(0.86f, 0.46f, 0.54f), yaw);
                }
            }

            void AddBench(Vector3 p, float yaw)
            {
                Quaternion q = Quaternion.Euler(0, yaw, 0);
                mbStone.AddBox(p + q * new Vector3(-0.68f, 0f, 0f), new Vector3(0.18f, 0.42f, 0.48f), yaw);
                mbStone.AddBox(p + q * new Vector3(0.68f, 0f, 0f), new Vector3(0.18f, 0.42f, 0.48f), yaw);
                mbWood.AddBox(p + Vector3.up * 0.42f, new Vector3(1.75f, 0.08f, 0.46f), yaw);
                mbWood.AddBox(p + q * new Vector3(0f, 0.58f, -0.22f), new Vector3(1.75f, 0.36f, 0.07f), yaw);
            }

            void AddStreetTree(Vector3 p, float h)
            {
                // aiuola in pietra leccese + tronco slanciato + chioma a ombrello mediterraneo alta da terra
                mbStone.AddBox(p, new Vector3(1.25f, 0.16f, 1.25f), 0f);
                mbTrunk.AddCylinder(p + Vector3.up * 0.15f, 0.16f, h * 0.66f, 5, 0.11f);
                mbPine.AddCylinder(p + Vector3.up * (h * 0.62f), h * 0.34f, h * 0.18f, 7, h * 0.36f);
                mbOlive.AddCylinder(p + Vector3.up * (h * 0.78f), h * 0.32f, h * 0.18f, 7, h * 0.10f);
            }

            bool FreePoint(Vector3 p, float buildingMargin = 0.4f, float roadMargin = 0.15f)
            {
                var p2 = new Vector2(p.x, p.z);
                return world.IsOnLand(p)
                    && !world.IsInsidePoiClearance(p2, 1.2f)
                    && !InsideAnyBuilding(p2, buildingPolys, buildingMargin)
                    && !OnAnyRoad(p2, roadMargin);
            }

            // --- 1. lungo le strade urbane
            const float LampSpacing = 28f;
            const float LampMinSq = 22f * 22f;
            const float FurnSpacing = 24f;
            const float FurnMinSq = 18f * 18f;
            const float TreeSpacing = 32f;
            const float TreeMinSq = 24f * 24f;
            int lampCounter = 0;

            foreach (var way in data.ways)
            {
                bool isPed = way.kind == "pedestrian" || way.kind == "living_street";
                bool isMain = way.kind == "secondary" || way.kind == "tertiary" || way.kind == "primary";
                bool isRes = way.kind == "residential";
                if (!isPed && !isMain && !isRes) continue;

                var pts = ToPoints(way.points, center, shift);
                if (pts.Count < 2) continue;

                float lampAcc = LampSpacing * 0.45f;
                float furnAcc = FurnSpacing * 0.75f;
                float treeAcc = TreeSpacing * 0.5f;
                float bollardAcc = 5f;
                int sideSign = 1;
                float curbOffset = way.width * 0.5f + 0.55f;

                for (int i = 0; i < pts.Count - 1; i++)
                {
                    Vector3 a = pts[i], b = pts[i + 1];
                    float seg = Vector3.Distance(a, b);
                    if (seg < 0.5f) continue;
                    Vector3 dir = (b - a) / seg;
                    Vector3 side = Vector3.Cross(Vector3.up, dir).normalized;
                    float wayYaw = Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg;

                    // lampioni + cestini
                    float pos = lampAcc;
                    while (pos < seg)
                    {
                        Vector3 p = a + dir * pos + side * (sideSign * curbOffset);
                        var p2 = new Vector2(p.x, p.z);
                        if (FreePoint(p, 0.4f) && !TooClose(lamps, p2, LampMinSq))
                        {
                            lamps.Add(p2);
                            AddLamp(p);
                            lampCounter++;
                            if (lampCounter % 3 == 0)
                            {
                                Vector3 binP = p + dir * 0.85f;
                                if (FreePoint(binP, 0.3f)) AddTrashBin(binP);
                            }
                            sideSign = -sideSign;
                        }
                        pos += LampSpacing;
                    }
                    lampAcc = pos - seg;

                    // fioriere e panchine sul marciapiede opposto
                    pos = furnAcc;
                    while (pos < seg)
                    {
                        float fSide = -sideSign;
                        Vector3 p = a + dir * pos + side * (fSide * (curbOffset + 0.35f));
                        var p2 = new Vector2(p.x, p.z);
                        if (FreePoint(p, 0.65f) && !TooClose(furniture, p2, FurnMinSq) && !TooClose(lamps, p2, 4f))
                        {
                            furniture.Add(p2);
                            float faceYaw = Mathf.Atan2(-fSide * side.x, -fSide * side.z) * Mathf.Rad2Deg;
                            if ((isPed || way.width >= 8.5f) && rng.NextDouble() < 0.42)
                                AddBench(p, faceYaw);
                            else
                                AddPlanter(p, wayYaw, rng.NextDouble() < 0.55);
                        }
                        pos += FurnSpacing;
                    }
                    furnAcc = pos - seg;

                    // dissuasori sulle vie pedonali
                    if (isPed)
                    {
                        pos = bollardAcc;
                        while (pos < seg)
                        {
                            for (int s = -1; s <= 1; s += 2)
                            {
                                Vector3 bp = a + dir * pos + side * (s * (way.width * 0.5f + 0.15f));
                                if (FreePoint(bp, 0.3f))
                                    mbIron.AddCylinder(bp, 0.08f, 0.76f, 6, 0.07f);
                            }
                            pos += 9.5f;
                        }
                        bollardAcc = pos - seg;
                    }

                    // alberi urbani lungo i viali larghi (secondary/tertiary/primary >= 8 m)
                    if (isMain && way.width >= 8f)
                    {
                        pos = treeAcc;
                        while (pos < seg)
                        {
                            Vector3 tp = a + dir * pos + side * (sideSign * (way.width * 0.5f + 1.35f));
                            var tp2 = new Vector2(tp.x, tp.z);
                            if (FreePoint(tp, 2.2f, 0.9f) && !TooClose(trees, tp2, TreeMinSq) && !TooClose(lamps, tp2, 9f))
                            {
                                trees.Add(tp2);
                                AddStreetTree(tp, 5.4f + (float)rng.NextDouble() * 1.4f);
                            }
                            pos += TreeSpacing;
                        }
                        treeAcc = pos - seg;
                    }
                }
            }

            // --- 2. arredo perimetrale delle piazze OSM (esclusa Piazza San Pietro che ha il suo prefab CC0)
            foreach (var plaza in plazaAreas)
            {
                if (plaza.name.IndexOf("San Pietro", StringComparison.OrdinalIgnoreCase) >= 0)
                    continue;
                var pts = plaza.pts;
                if (pts.Count < 3) continue;
                var poly2 = new List<Vector2>(pts.Count);
                foreach (var q in pts) poly2.Add(new Vector2(q.x, q.z));
                if (poly2.Count > 3 && (poly2[0] - poly2[poly2.Count - 1]).sqrMagnitude < 0.01f)
                    poly2.RemoveAt(poly2.Count - 1);
                if (poly2.Count < 3) continue;
                bool ccw = PolygonUtil.SignedArea(poly2) > 0;

                float walked = 0f;
                for (int i = 0; i < poly2.Count; i++)
                {
                    Vector2 a2 = poly2[i], b2 = poly2[(i + 1) % poly2.Count];
                    if (!ccw) { var tmp = a2; a2 = b2; b2 = tmp; }
                    float ln = Vector2.Distance(a2, b2);
                    if (ln < 6f) continue;
                    Vector2 u = (b2 - a2) / ln;
                    Vector2 inward = new Vector2(-u.y, u.x); // verso l'interno della piazza (poligono CCW)
                    float t = 4.5f;
                    while (t < ln - 3.5f)
                    {
                        Vector2 p2 = a2 + u * t + inward * 2.4f;
                        Vector3 p = new Vector3(p2.x, 0f, p2.y);
                        if (PolygonUtil.Contains(poly2, p2) && FreePoint(p, 1.0f) && !TooClose(furniture, p2, 81f))
                        {
                            furniture.Add(p2);
                            float faceYaw = Mathf.Atan2(inward.x, inward.y) * Mathf.Rad2Deg;
                            int slot = Mathf.RoundToInt((walked + t) / 10f);
                            if (slot % 2 == 0)
                            {
                                AddBench(p, faceYaw);
                                Vector3 potP = p + new Vector3(u.x, 0f, u.y) * 1.45f;
                                if (FreePoint(potP, 0.6f)) AddPlanter(potP, faceYaw, true);
                            }
                            else if (!TooClose(lamps, p2, 121f))
                            {
                                lamps.Add(p2);
                                AddLamp(p);
                                Vector3 binP = p + new Vector3(u.x, 0f, u.y) * 0.9f;
                                if (FreePoint(binP, 0.4f)) AddTrashBin(binP);
                            }
                        }
                        t += 11f;
                    }
                    walked += ln;
                }
            }
        }

        static bool InsideAnyBuilding(Vector2 p, List<(Vector2 min, Vector2 max, List<Vector2> poly)> polys, float margin = 0.3f)
        {
            for (int i = 0; i < polys.Count; i++)
            {
                var b = polys[i];
                if (p.x < b.min.x - margin || p.x > b.max.x + margin || p.y < b.min.y - margin || p.y > b.max.y + margin)
                    continue;
                if (PolygonUtil.Contains(b.poly, p)) return true;
                if (margin > 0.5f)
                {
                    // verifica rapida dei 4 punti cardinali attorno al margine per alberi/arredi larghi
                    if (PolygonUtil.Contains(b.poly, p + new Vector2(margin, 0))
                        || PolygonUtil.Contains(b.poly, p + new Vector2(-margin, 0))
                        || PolygonUtil.Contains(b.poly, p + new Vector2(0, margin))
                        || PolygonUtil.Contains(b.poly, p + new Vector2(0, -margin)))
                        return true;
                }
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
                mb.uvs.Add(p * 0.16f);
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
