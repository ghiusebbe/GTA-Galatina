using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Oggetti ripetuti della campagna (ulivi, pajare...) da Resources/Salento/Props/*.json,
    /// esportati da Tools/modelli/props_campagna.py. Vengono copiati nelle mesh unite (MeshBatcher):
    /// migliaia di ulivi costano poche draw call.
    /// </summary>
    public class PropLibrary
    {
        // tex (facoltativo): texture in Resources/Salento/Textures/<tex>; uv (facoltativo): coordinate texture per vertice
        [Serializable] class PropMat { public string name; public string tex; public List<float> color = new List<float>(); }
        [Serializable] class PropPart { public int m; public List<float> v = new List<float>(); public List<float> n = new List<float>(); public List<float> uv = new List<float>(); public List<int> t = new List<int>(); }
        [Serializable] class PropJson { public List<PropMat> materials = new List<PropMat>(); public List<PropPart> parts = new List<PropPart>(); }

        class Part
        {
            public Material mat;
            public bool solid;       // tronchi, pietre: con collider; foglie: senza
            public Vector3[] v, n;
            public Vector2[] uv;     // null: coordinate "a parete" calcolate al momento
            public int[] t;
        }

        readonly Dictionary<string, List<Part>> m_props = new Dictionary<string, List<Part>>();

        public static PropLibrary Load(SalentoMaterials mats)
        {
            var lib = new PropLibrary();
            foreach (var ta in Resources.LoadAll<TextAsset>("Salento/Props"))
            {
                try
                {
                    var json = JsonUtility.FromJson<PropJson>(ta.text);
                    var parts = new List<Part>();
                    foreach (var p in json.parts)
                    {
                        var pm = json.materials[p.m];
                        var color = new Color(pm.color[0], pm.color[1], pm.color[2]);
                        // le pietre a secco usano la texture delle pietre, i vetri dei lampioni il vetro caldo,
                        // gli oggetti da Poly Haven la loro texture, le altre parti il loro colore
                        Material mat;
                        if (pm.name.StartsWith("pietra_a_secco")) mat = mats.PietraSeccaTinta(pm.name, color);
                        else if (pm.name.StartsWith("lanterna")) mat = mats.Lanterna;
                        else if (pm.name.StartsWith("vetro")) mat = mats.Vetro;
                        else if (!string.IsNullOrEmpty(pm.tex))
                            mat = mats.Get("prop_" + pm.name, color, 0.1f, Resources.Load<Texture2D>("Salento/Textures/" + pm.tex));
                        else mat = mats.Get("prop_" + pm.name, color);
                        var part = new Part
                        {
                            mat = mat,
                            solid = !pm.name.Contains("foglie") && !pm.name.StartsWith("vetro"),
                            v = new Vector3[p.v.Count / 3],
                            n = new Vector3[p.n.Count / 3],
                            uv = p.uv.Count > 0 ? new Vector2[p.uv.Count / 2] : null,
                            t = p.t.ToArray(),
                        };
                        if (part.uv != null)
                            for (int i = 0; i < part.uv.Length; i++) part.uv[i] = new Vector2(p.uv[i * 2], p.uv[i * 2 + 1]);
                        for (int i = 0; i < part.v.Length; i++)
                        {
                            part.v[i] = new Vector3(p.v[i * 3], p.v[i * 3 + 1], p.v[i * 3 + 2]);
                            part.n[i] = new Vector3(p.n[i * 3], p.n[i * 3 + 1], p.n[i * 3 + 2]);
                        }
                        parts.Add(part);
                    }
                    lib.m_props[ta.name] = parts;
                }
                catch (Exception e)
                {
                    Debug.LogWarning($"[Salento] Oggetto '{ta.name}' non valido: {e.Message}");
                }
            }
            return lib;
        }

        public bool Has(string name) => m_props.ContainsKey(name);

        /// <summary>Tutte le varianti con questo prefisso (es. "ulivo_" → ulivo_1..4).</summary>
        public List<string> Variants(string prefix)
        {
            var list = new List<string>();
            foreach (var k in m_props.Keys)
                if (k.StartsWith(prefix)) list.Add(k);
            list.Sort(string.CompareOrdinal);
            return list;
        }

        /// <summary>Aggiunge una copia dell'oggetto: le parti solide in 'solid' (con collider), le altre in 'deco'.</summary>
        public void Add(string name, MeshBatcher solid, MeshBatcher deco, Vector3 pos, float yawDeg, float scale)
        {
            if (!m_props.TryGetValue(name, out var parts)) return;
            Quaternion r = Quaternion.Euler(0, yawDeg, 0);
            foreach (var part in parts)
            {
                var mb = (part.solid ? solid : deco).Get(part.mat);
                int off = mb.vertices.Count;
                for (int i = 0; i < part.v.Length; i++)
                {
                    Vector3 w = pos + r * (part.v[i] * scale);
                    mb.vertices.Add(w);
                    mb.normals.Add(r * part.n[i]);
                    // coordinate texture del modello, oppure "a parete" (vanno bene per le pietre delle pajare)
                    mb.uvs.Add(part.uv != null ? part.uv[i] : new Vector2((w.x + w.z) * 0.5f, w.y));
                }
                for (int i = 0; i < part.t.Length; i++)
                    mb.triangles.Add(off + part.t[i]);
            }
        }
    }

    /// <summary>
    /// MeshBatcher divisi per blocchi di territorio: Unity può non disegnare i blocchi fuori dall'inquadratura.
    /// </summary>
    public class ChunkedBatcher
    {
        readonly Transform m_parent;
        readonly string m_name;
        readonly bool m_collider;
        readonly float m_cell;
        readonly Dictionary<Vector2Int, MeshBatcher> m_cells = new Dictionary<Vector2Int, MeshBatcher>();

        public ChunkedBatcher(Transform parent, string name, bool collider, float cellSize = 600f)
        {
            m_parent = parent;
            m_name = name;
            m_collider = collider;
            m_cell = cellSize;
        }

        public MeshBatcher At(Vector3 p)
        {
            var key = new Vector2Int(Mathf.FloorToInt(p.x / m_cell), Mathf.FloorToInt(p.z / m_cell));
            if (!m_cells.TryGetValue(key, out var b))
                m_cells[key] = b = new MeshBatcher(m_parent, $"{m_name}_{key.x}_{key.y}", m_collider);
            return b;
        }

        public void Flush()
        {
            foreach (var b in m_cells.Values) b.Flush();
        }
    }
}
