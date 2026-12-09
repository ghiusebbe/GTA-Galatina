using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Genera un paese salentino "tipo": isolati con case a corte (bianche a calce, tetti piani a terrazza),
    /// centro storico più fitto e con vicoli stretti, periferia più rada.
    /// Le città sono generate a scala 1:1, indipendentemente dalla scala della mappa.
    ///
    /// Per avere le strade VERE di un paese (es. Galatina) usa Tools/osm_to_salento.py:
    /// se esiste Resources/Salento/towns/&lt;id&gt;.json viene usato quello al posto della griglia procedurale.
    /// </summary>
    public static class TownGenerator
    {
        public static System.Collections.IEnumerator Build(SalentoWorld world, TownData town, Vector3 center,
            MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, int seed)
        {
            if (world.TryGetOsmTown(town.id, out var osm))
                return OsmTownBuilder.Build(world, town, center, osm, buildings, props, mats, seed);
            BuildGrid(world, town, center, buildings, props, mats, seed);
            return null;
        }

        static void BuildGrid(SalentoWorld world, TownData town, Vector3 center,
            MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, int seed)
        {

            var rng = new System.Random(seed);
            System.Func<float> R = () => (float)rng.NextDouble();

            float gridAngle = R() * 90f;
            Quaternion rot = Quaternion.Euler(0, gridAngle, 0);
            float density = Mathf.Clamp01(town.density);
            float block = Mathf.Lerp(72f, 46f, density);
            float street = Mathf.Lerp(11f, 7f, density);
            float pitch = block + street;
            int n = Mathf.CeilToInt(town.radius / pitch) + 1;

            // strade solo visive: il collider è la terra sottostante (tutto è in piano)
            var streets = props.Get(mats.Basolato);
            var streetsOuter = props.Get(mats.Asfalto);

            // strade della griglia: strisce che attraversano il paese, tagliate dal cerchio dell'abitato
            for (int axis = 0; axis < 2; axis++)
            for (int i = -n; i <= n; i++)
            {
                float off = (i + 0.5f) * pitch;
                if (Mathf.Abs(off) >= town.radius) continue;
                float half = Mathf.Sqrt(town.radius * town.radius - off * off);
                Vector3 a = axis == 0 ? new Vector3(off, 0, -half) : new Vector3(-half, 0, off);
                Vector3 b = axis == 0 ? new Vector3(off, 0, half) : new Vector3(half, 0, off);
                a = center + rot * a; b = center + rot * b;
                bool historic = Mathf.Abs(off) < town.radius * 0.35f;
                (historic ? streets : streetsOuter).AddRibbon(new[] { a, b }, street, 0.05f);
            }

            for (int gx = -n; gx <= n; gx++)
            for (int gz = -n; gz <= n; gz++)
            {
                Vector3 local = new Vector3(gx * pitch, 0, gz * pitch);
                float distNorm = local.magnitude / town.radius;
                // bordo irregolare dell'abitato
                float edge = 0.85f + 0.3f * Mathf.PerlinNoise(seed * 0.001f + gx * 0.4f, gz * 0.4f);
                if (distNorm > edge) continue;

                Vector3 blockCenter = center + rot * local;
                if (!world.IsOnLand(blockCenter)) continue;

                bool historic = distNorm < 0.35f;
                BuildBlock(world, blockCenter, gridAngle, block, historic, distNorm, buildings, props, mats, rng);
            }
        }

        static void BuildBlock(SalentoWorld world, Vector3 c, float yaw, float block, bool historic, float distNorm,
            MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, System.Random rng)
        {
            System.Func<float> R = () => (float)rng.NextDouble();
            Quaternion rot = Quaternion.Euler(0, yaw, 0);
            float half = block * 0.5f;
            float depthMax = historic ? Mathf.Min(16f, half - 2f) : Mathf.Min(13f, half - 5f);
            var palette = mats.CaseColori;

            // base urbana lastricata sotto l'isolato (evita la terra rossa tra corti e marciapiedi)
            Vector3 p0 = c + rot * new Vector3(-half - 1.5f, 0.018f, -half - 1.5f);
            Vector3 p1 = c + rot * new Vector3(-half - 1.5f, 0.018f,  half + 1.5f);
            Vector3 p2 = c + rot * new Vector3( half + 1.5f, 0.018f,  half + 1.5f);
            Vector3 p3 = c + rot * new Vector3( half + 1.5f, 0.018f, -half - 1.5f);
            props.Get(historic ? mats.Basolato : mats.Lastrico).AddQuad(p0, p1, p2, p3, 0.16f);

            // 4 lati dell'isolato: case a schiera sul fronte strada, corte (cortile) nel mezzo
            for (int side = 0; side < 4; side++)
            {
                float sideYaw = side * 90f;
                Quaternion sr = rot * Quaternion.Euler(0, sideYaw, 0);
                // gli angoli li prendono i lati 0 e 2
                float start = (side % 2 == 0) ? -half : -half + depthMax;
                float end = (side % 2 == 0) ? half : half - depthMax;
                float x = start;
                while (x < end - 4f)
                {
                    float w = Mathf.Min(historic ? Mathf.Lerp(6f, 10f, R()) : Mathf.Lerp(8f, 14f, R()), end - x);
                    float d = Mathf.Lerp(depthMax * 0.6f, depthMax, R());
                    Vector3 lotLocal = new Vector3(x + w * 0.5f, 0, -half + d * 0.5f);
                    Vector3 lot = c + sr * lotLocal;
                    x += w;

                    Vector2 lot2 = new Vector2(lot.x, lot.z);
                    if (!world.IsOnLand(lot)) continue;
                    if (world.IsInsidePoiClearance(lot2, Mathf.Max(w, d) * 0.5f)) continue;
                    if (world.DistanceToNearestRoad(lot2, out _) < Mathf.Max(w, d) * 0.5f + 1.5f) continue;

                    // periferia: lotti vuoti, giardini con muretto e qualche villetta
                    float emptyChance = historic ? 0.04f : Mathf.Lerp(0.1f, 0.45f, distNorm);
                    if (R() < emptyChance)
                    {
                        Wall(buildings.Get(mats.PietraSecca), lot, w, d, yaw + sideYaw, 1.6f);
                        continue;
                    }

                    int floors = historic ? (R() < 0.55f ? 2 : 1) : (R() < 0.25f ? 2 : 1);
                    float h = floors * 3.6f + (R() < 0.3f ? 0.6f : 0f);
                    var mat = historic && R() < 0.25f ? mats.PietraLeccese : palette[rng.Next(palette.Length)];
                    float byaw = yaw + sideYaw;
                    buildings.Get(mat).AddBox(lot, new Vector3(w - 0.15f, h, d), byaw);

                    // parapetto della terrazza (il "pàramu")
                    props.Get(mat).AddBox(lot + Vector3.up * h, new Vector3(w - 0.15f, 0.5f, d), byaw);

                    // portone e finestre verdi sul fronte strada
                    Vector3 front = lot + sr * new Vector3(0, 0, -d * 0.5f - 0.05f);
                    props.Get(mats.Infisso).AddBox(front + sr * new Vector3((R() - 0.5f) * (w - 3f), 0, 0), new Vector3(1.4f, 2.4f, 0.12f), byaw);
                    if (floors == 2)
                        props.Get(mats.Infisso).AddBox(front + Vector3.up * 4.4f, new Vector3(1.1f, 1.6f, 0.12f), byaw);

                    // ogni tanto una "loggia" o un balcone in pietra
                    if (floors == 2 && R() < 0.2f)
                        props.Get(mats.PietraLeccese).AddBox(front + Vector3.up * 3.6f + sr * new Vector3(0, 0, -0.5f), new Vector3(2.4f, 0.25f, 1f), byaw);
                }
            }

            // nella corte: un albero di limoni o di fichi
            if (R() < 0.5f && world.IsOnLand(c))
            {
                props.Get(mats.Tronco).AddCylinder(c, 0.18f, 2.2f, 5);
                props.Get(mats.Pino).AddBox(c + Vector3.up * 1.8f, new Vector3(2.6f, 2.2f, 2.6f), R() * 90f);
            }
        }

        public static void Wall(MeshBuilder mb, Vector3 center, float w, float d, float yaw, float h)
        {
            Quaternion r = Quaternion.Euler(0, yaw, 0);
            const float t = 0.5f;
            mb.AddBox(center + r * new Vector3(0, 0, -d * 0.5f), new Vector3(w, h, t), yaw);
            mb.AddBox(center + r * new Vector3(0, 0, d * 0.5f), new Vector3(w, h, t), yaw);
            mb.AddBox(center + r * new Vector3(-w * 0.5f, 0, 0), new Vector3(t, h, d), yaw);
            mb.AddBox(center + r * new Vector3(w * 0.5f, 0, 0), new Vector3(t, h, d), yaw);
        }
    }
}
