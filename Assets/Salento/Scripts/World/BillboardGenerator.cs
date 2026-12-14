using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Cartelloni pubblicitari lungo le strade extraurbane, con i manifesti di Resources/Salento/Pubblicita
    /// (marchi storpiati o inventati, disegnati da Tools/genera_pubblicita.py).
    /// </summary>
    public static class BillboardGenerator
    {
        public static void Build(SalentoWorld world, MeshBatcher solid, SalentoMaterials m, float spacing = 1100f)
        {
            var ads = Resources.LoadAll<Texture2D>("Salento/Pubblicita");
            if (ads == null || ads.Length == 0) return;
            var materials = new Dictionary<Texture2D, Material>();

            var parent = new GameObject("Cartelloni").transform;
            parent.SetParent(world.transform, false);
            int adIndex = 0, side = 1, count = 0;

            foreach (var entry in world.Roads2D)
            {
                if (entry.road.kind == "ferrovia") continue;
                var line = entry.line;
                float next = spacing * 0.5f; // distanza dal prossimo cartellone, misurata lungo la strada
                for (int i = 0; i < line.Count - 1; i++)
                {
                    Vector2 a = line[i], b = line[i + 1];
                    float len = (b - a).magnitude;
                    if (len < 0.01f) continue;
                    Vector2 dir = (b - a) / len;
                    float t = next;
                    for (; t <= len; t += spacing)
                    {
                        Vector2 onRoad = a + dir * t;
                        Vector2 normal = new Vector2(dir.y, -dir.x) * side;
                        side = -side;
                        Vector2 p2 = onRoad + normal * (entry.road.width * 0.5f + 9f);
                        var p = new Vector3(p2.x, 0, p2.y);
                        if (!world.IsOnLand(p) || world.IsInsideAnyTown(p2, 40f) || world.IsInsidePoiClearance(p2, 10f))
                            continue;
                        if (world.DistanceToNearestRoad(p2, out _) < 4f) continue;

                        // il manifesto guarda la strada (facciata = -Z locale, come per gli edifici)
                        Vector2 toRoad = -normal;
                        float yaw = Mathf.Atan2(-toRoad.x, -toRoad.y) * Mathf.Rad2Deg;
                        Quaternion r = Quaternion.Euler(0, yaw, 0);

                        for (int s = -1; s <= 1; s += 2)
                            solid.Get(m.Ferro).AddCylinder(p + r * new Vector3(2.4f * s, 0, 0.3f), 0.15f, 7.6f, 6);
                        solid.Get(m.Lastrico).AddBox(p + Vector3.up * 4.6f, new Vector3(6.6f, 3.5f, 0.3f), yaw);

                        Quad(parent, Mat(materials, ads[adIndex++ % ads.Length]), p + Vector3.up * 6.35f + r * new Vector3(0, 0, -0.17f), r);
                        Quad(parent, Mat(materials, ads[adIndex++ % ads.Length]), p + Vector3.up * 6.35f + r * new Vector3(0, 0, 0.17f), r * Quaternion.Euler(0, 180, 0));
                        count++;
                    }
                    next = t - len;
                }
            }
            Debug.Log($"[Salento] {count} cartelloni pubblicitari");
        }

        internal static Material Mat(Dictionary<Texture2D, Material> cache, Texture2D t)
        {
            if (!cache.TryGetValue(t, out var mat))
            {
                var sh = Shader.Find("Unlit/Texture") ?? Shader.Find("Standard");
                cache[t] = mat = new Material(sh) { mainTexture = t, name = "manifesto_" + t.name };
            }
            return mat;
        }

        internal static void Quad(Transform parent, Material mat, Vector3 pos, Quaternion rot, float largo = 6.2f, float alto = 3.1f)
        {
            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            q.name = "Manifesto";
            SalentoWorld.SafeDestroy(q.GetComponent<Collider>());
            q.transform.SetParent(parent, false);
            q.transform.SetPositionAndRotation(Rilievo.Su(pos), rot);
            q.transform.localScale = new Vector3(largo, alto, 1f);
            q.GetComponent<MeshRenderer>().sharedMaterial = mat;
        }
    }
}
