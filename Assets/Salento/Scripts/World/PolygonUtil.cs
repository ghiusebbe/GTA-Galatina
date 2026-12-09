using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    public static class PolygonUtil
    {
        public static float SignedArea(IList<Vector2> poly)
        {
            float a = 0f;
            for (int i = 0, j = poly.Count - 1; i < poly.Count; j = i++)
                a += (poly[j].x * poly[i].y) - (poly[i].x * poly[j].y);
            return a * 0.5f;
        }

        public static bool Contains(IList<Vector2> poly, Vector2 p)
        {
            bool inside = false;
            for (int i = 0, j = poly.Count - 1; i < poly.Count; j = i++)
            {
                if (((poly[i].y > p.y) != (poly[j].y > p.y)) &&
                    (p.x < (poly[j].x - poly[i].x) * (p.y - poly[i].y) / (poly[j].y - poly[i].y) + poly[i].x))
                    inside = !inside;
            }
            return inside;
        }

        public static Vector2 ClosestPointOnSegment(Vector2 a, Vector2 b, Vector2 p)
        {
            Vector2 ab = b - a;
            float t = Mathf.Clamp01(Vector2.Dot(p - a, ab) / Mathf.Max(ab.sqrMagnitude, 1e-6f));
            return a + ab * t;
        }

        public static Vector2 ClosestPointOnPolygonEdge(IList<Vector2> poly, Vector2 p, out Vector2 inwardNormal)
        {
            float best = float.MaxValue;
            Vector2 bestPt = p;
            inwardNormal = Vector2.zero;
            bool ccw = SignedArea(poly) > 0;
            for (int i = 0, j = poly.Count - 1; i < poly.Count; j = i++)
            {
                Vector2 c = ClosestPointOnSegment(poly[j], poly[i], p);
                float d = (c - p).sqrMagnitude;
                if (d < best)
                {
                    best = d;
                    bestPt = c;
                    Vector2 e = (poly[i] - poly[j]).normalized;
                    // per un poligono antiorario l'interno è a sinistra del lato
                    inwardNormal = ccw ? new Vector2(-e.y, e.x) : new Vector2(e.y, -e.x);
                }
            }
            return bestPt;
        }

        public static float DistanceToPolyline(IList<Vector2> line, Vector2 p)
        {
            float best = float.MaxValue;
            for (int i = 0; i < line.Count - 1; i++)
                best = Mathf.Min(best, (ClosestPointOnSegment(line[i], line[i + 1], p) - p).magnitude);
            return best;
        }

        /// <summary>Triangolazione "ear clipping" di un poligono semplice. Restituisce indici con facce rivolte verso l'alto (+Y) se il poligono è sul piano XZ.</summary>
        public static List<int> Triangulate(IList<Vector2> poly)
        {
            var result = new List<int>();
            int n = poly.Count;
            if (n < 3) return result;

            var idx = new List<int>(n);
            bool ccw = SignedArea(poly) > 0;
            for (int i = 0; i < n; i++) idx.Add(ccw ? i : n - 1 - i);

            int guard = 0;
            while (idx.Count > 3 && guard++ < 10000)
            {
                bool clipped = false;
                for (int k = 0; k < idx.Count; k++)
                {
                    int i0 = idx[(k + idx.Count - 1) % idx.Count], i1 = idx[k], i2 = idx[(k + 1) % idx.Count];
                    Vector2 a = poly[i0], b = poly[i1], c = poly[i2];
                    if (Cross(b - a, c - b) <= 0) continue; // vertice riflesso
                    bool anyInside = false;
                    for (int m = 0; m < idx.Count; m++)
                    {
                        int im = idx[m];
                        if (im == i0 || im == i1 || im == i2) continue;
                        if (PointInTriangle(poly[im], a, b, c)) { anyInside = true; break; }
                    }
                    if (anyInside) continue;
                    AddUpTriangle(result, i0, i1, i2);
                    idx.RemoveAt(k);
                    clipped = true;
                    break;
                }
                if (!clipped)
                {
                    // poligono degenere (lati che si toccano): si chiude il primo vertice convesso anche se l'orecchio
                    // non è pulito, così non resta un buco nella terra; se non ce n'è nessuno ci si ferma
                    for (int k = 0; k < idx.Count && !clipped; k++)
                    {
                        int i0 = idx[(k + idx.Count - 1) % idx.Count], i1 = idx[k], i2 = idx[(k + 1) % idx.Count];
                        if (Cross(poly[i1] - poly[i0], poly[i2] - poly[i1]) <= 0) continue;
                        AddUpTriangle(result, i0, i1, i2);
                        idx.RemoveAt(k);
                        clipped = true;
                    }
                    if (!clipped) break;
                }
            }
            if (idx.Count == 3)
                AddUpTriangle(result, idx[0], idx[1], idx[2]);
            return result;
        }

        // Il poligono è antiorario nel piano (x, z). Visto dall'alto in Unity (x a destra, z in alto)
        // l'antiorario corrisponde a una faccia rivolta verso il basso: invertiamo l'ordine.
        static void AddUpTriangle(List<int> list, int a, int b, int c)
        {
            list.Add(a); list.Add(c); list.Add(b);
        }

        static float Cross(Vector2 a, Vector2 b) => a.x * b.y - a.y * b.x;

        static bool PointInTriangle(Vector2 p, Vector2 a, Vector2 b, Vector2 c)
        {
            float d1 = Cross(b - a, p - a), d2 = Cross(c - b, p - b), d3 = Cross(a - c, p - c);
            bool hasNeg = d1 < 0 || d2 < 0 || d3 < 0, hasPos = d1 > 0 || d2 > 0 || d3 > 0;
            return !(hasNeg && hasPos);
        }
    }
}
