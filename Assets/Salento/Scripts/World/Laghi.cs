using System.Collections.Generic;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Laghetti: acqua ferma a una quota diversa dal mare, dal campo "lago" del luogo in world.json (la cava di bauxite di Otranto).
    /// Qui c'è il pelo dell'acqua da disegnare e la domanda "sono sopra un'acqua, e a che quota?", che fanno il nuoto, la telecamera,
    /// le auto e i colpi del cannone. Il fondo e le rive li porta il modello 3D del luogo.
    /// </summary>
    public static class Laghi
    {
        sealed class Lago
        {
            public List<Vector2> giro;
            public Vector2 min, max;
            public float pelo;
        }

        static readonly Dictionary<string, Lago> s_laghi = new Dictionary<string, Lago>();
        static Material s_acqua;

        /// <summary>Stende l'acqua del luogo. p = punto del luogo sul terreno (la quota del lago è riferita a lui).</summary>
        public static void Crea(string id, LagoData dati, Vector3 p, Quaternion r, Transform padre, SalentoMaterials m)
        {
            if (dati == null || string.IsNullOrEmpty(dati.giro)) return;
            var giro = new List<Vector2>();
            foreach (var q in SalentoWorld.LeggiSagoma(dati.giro, Vector3.zero))
            {
                Vector3 g = p + r * new Vector3(q.x, 0f, q.y);
                giro.Add(new Vector2(g.x, g.z));
            }
            if (giro.Count < 3) return;
            var lago = new Lago { giro = giro, min = giro[0], max = giro[0], pelo = p.y + dati.quota };
            foreach (var q in giro) { lago.min = Vector2.Min(lago.min, q); lago.max = Vector2.Max(lago.max, q); }
            s_laghi[id] = lago;

            // vertici attorno al centro del riquadro: in fondo alla mappa le coordinate piene perdono precisione
            Vector2 c = (lago.min + lago.max) * 0.5f;
            var v = new Vector3[giro.Count];
            var n = new Vector3[giro.Count];
            for (int i = 0; i < v.Length; i++)
            {
                v[i] = new Vector3(giro[i].x - c.x, 0f, giro[i].y - c.y);
                n[i] = Vector3.up;
            }
            var mesh = new Mesh { name = "lago", vertices = v, normals = n, triangles = PolygonUtil.Triangulate(giro).ToArray() };
            mesh.RecalculateBounds();
            var go = new GameObject("Lago");
            go.transform.SetParent(padre, false);
            go.transform.position = new Vector3(c.x, lago.pelo, c.y);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var disegno = go.AddComponent<MeshRenderer>();
            disegno.sharedMaterial = Acqua(m);
            disegno.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        /// <summary>Verde smeraldo e quasi ferma: l'acqua del mare con altri colori e le onde piccole.</summary>
        internal static Material Acqua(SalentoMaterials m)
        {
            if (s_acqua != null) return s_acqua;
            s_acqua = new Material(m.Mare) { name = "acqua_lago" };
            s_acqua.color = new Color(0.03f, 0.36f, 0.29f, 0.86f);
            s_acqua.SetColor("_Fondo", new Color(0.02f, 0.21f, 0.20f, 1f));
            s_acqua.SetFloat("_Forza", 0.22f);
            s_acqua.SetVector("_Passo", new Vector4(2.2f, 0.8f, 0f, 0f));
            return s_acqua;
        }

        /// <summary>Il punto è sopra o sotto un laghetto? pelo = quota della sua acqua.</summary>
        public static bool Pelo(Vector3 p, out float pelo)
        {
            foreach (var l in s_laghi.Values)
                if (p.x >= l.min.x && p.x <= l.max.x && p.z >= l.min.y && p.z <= l.max.y && PolygonUtil.Contains(l.giro, new Vector2(p.x, p.z)))
                {
                    pelo = l.pelo;
                    return true;
                }
            pelo = 0f;
            return false;
        }
    }
}
