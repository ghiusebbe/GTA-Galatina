using System.Collections.Generic;
using Unity.Collections;
using Unity.Jobs;
using UnityEngine;
using UnityEngine.Rendering;

namespace Salento.World
{
    /// <summary>
    /// Accumula geometria semplice (box, cilindri, coni, quad) e la trasforma in pochi Mesh grandi,
    /// uno per materiale, così migliaia di casette costano pochissime draw call.
    /// </summary>
    public class MeshBuilder
    {
        public readonly List<Vector3> vertices = new List<Vector3>();
        public readonly List<Vector3> normals = new List<Vector3>();
        public readonly List<Vector2> uvs = new List<Vector2>();
        public readonly List<int> triangles = new List<int>();

        public int VertexCount => vertices.Count;
        /// <summary>Geometria già alla quota del terreno (il suolo stesso): MeshBatcher non la posa di nuovo.</summary>
        public bool posata;
        /// <summary>Vertici "rigidi" (da, a, quota): un palazzo intero posato a una quota sola, vedi MeshBatcher.Ancora.</summary>
        public readonly List<(int da, int a, float quota)> ancore = new List<(int, int, float)>();
        internal int ancoraDa = -1;

        public void Clear()
        {
            vertices.Clear(); normals.Clear(); uvs.Clear(); triangles.Clear(); ancore.Clear();
        }

        /// <summary>Aggiunge un'altra geometria; con scalaMondo > 0 la texture segue le coordinate mondo.</summary>
        public void Unisci(MeshBuilder altra, float scalaMondo = 0f)
        {
            int o = vertices.Count;
            vertices.AddRange(altra.vertices); normals.AddRange(altra.normals); uvs.AddRange(altra.uvs);
            if (scalaMondo > 0f) for (int i = o; i < uvs.Count; i++) uvs[i] = new Vector2(vertices[i].x, vertices[i].z) * scalaMondo;
            foreach (int i in altra.triangles) triangles.Add(o + i);
        }

        public void AddQuad(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float uvScale = 0.25f)
        {
            // a-b-c-d in senso orario visto dal lato della normale; normale = (b-a) x (d-a)
            Vector3 n = Vector3.Cross(b - a, d - a).normalized;
            int i = vertices.Count;
            vertices.Add(a); vertices.Add(b); vertices.Add(c); vertices.Add(d);
            normals.Add(n); normals.Add(n); normals.Add(n); normals.Add(n);
            float w = (b - a).magnitude * uvScale, h = (d - a).magnitude * uvScale;
            uvs.Add(new Vector2(0, 0)); uvs.Add(new Vector2(w, 0)); uvs.Add(new Vector2(w, h)); uvs.Add(new Vector2(0, h));
            // ordine orario visto dal lato della normale (convenzione di Unity per le facce frontali)
            triangles.Add(i); triangles.Add(i + 1); triangles.Add(i + 3);
            triangles.Add(i + 1); triangles.Add(i + 2); triangles.Add(i + 3);
        }

        /// <summary>Box orientato: centro della base, dimensioni (larghezza X, altezza Y, profondità Z), rotazione attorno a Y.</summary>
        public void AddBox(Vector3 baseCenter, Vector3 size, float yawDeg, bool bottom = false)
        {
            Quaternion r = Quaternion.Euler(0, yawDeg, 0);
            float hx = size.x * 0.5f, hz = size.z * 0.5f, h = size.y;
            System.Func<float, float, float, Vector3> P = (x, y, z) => baseCenter + r * new Vector3(x, y, z);

            Vector3 b0 = P(-hx, 0, -hz), b1 = P(hx, 0, -hz), b2 = P(hx, 0, hz), b3 = P(-hx, 0, hz);
            Vector3 t0 = P(-hx, h, -hz), t1 = P(hx, h, -hz), t2 = P(hx, h, hz), t3 = P(-hx, h, hz);

            AddQuad(b0, t0, t1, b1); // sud
            AddQuad(b1, t1, t2, b2); // est
            AddQuad(b2, t2, t3, b3); // nord
            AddQuad(b3, t3, t0, b0); // ovest
            AddQuad(t0, t3, t2, t1); // tetto
            if (bottom)
                AddQuad(b0, b1, b2, b3);
        }

        /// <summary>
        /// Muretto a secco: sezione a trapezio (più largo alla base), lungo 'length' nella direzione yaw.
        /// Coordinate texture in metri: la texture delle pietre (2 m x 1 m) si ripete lungo il muro. 'grana' la ingrandisce
        /// (2 = 4 m x 2 m: i conci di tufo vengono 50 x 25 cm, come quelli veri).
        /// </summary>
        public void AddWall(Vector3 baseCenter, float length, float yawDeg, float baseWidth, float topWidth, float height, float grana = 1f)
        {
            Quaternion r = Quaternion.Euler(0, yawDeg, 0);
            float hl = length * 0.5f, b = baseWidth * 0.5f, t = topWidth * 0.5f;
            System.Func<float, float, float, Vector3> P = (x, y, z) => baseCenter + r * new Vector3(x, y, z);
            // lati (x = trasversale, z = lungo il muro)
            Vector3 lb0 = P(-b, 0, -hl), lb1 = P(-b, 0, hl), lt0 = P(-t, height, -hl), lt1 = P(-t, height, hl);
            Vector3 rb0 = P(b, 0, -hl), rb1 = P(b, 0, hl), rt0 = P(t, height, -hl), rt1 = P(t, height, hl);
            float u = length * 0.5f / grana, v = height / grana;
            QuadUV(lb1, lt1, lt0, lb0, 0, u, 0, v);       // lato sinistro
            QuadUV(rb0, rt0, rt1, rb1, 0, u, 0, v);       // lato destro
            QuadUV(lt0, lt1, rt1, rt0, 0, u, 0.8f, 1f);   // copertina in cima
            QuadUV(lb0, lt0, rt0, rb0, 0, baseWidth * 0.5f, 0, v); // testate
            QuadUV(rb1, rt1, lt1, lb1, 0, baseWidth * 0.5f, 0, v);
        }

        /// <summary>Quad con coordinate texture date (a-b-c-d in senso orario visto dal lato della normale).</summary>
        public void QuadUV(Vector3 a, Vector3 bb, Vector3 c, Vector3 d, float u0, float u1, float v0, float v1)
        {
            Vector3 n = Vector3.Cross(bb - a, d - a).normalized;
            int i = vertices.Count;
            vertices.Add(a); vertices.Add(bb); vertices.Add(c); vertices.Add(d);
            normals.Add(n); normals.Add(n); normals.Add(n); normals.Add(n);
            uvs.Add(new Vector2(u0, v0)); uvs.Add(new Vector2(u0, v1)); uvs.Add(new Vector2(u1, v1)); uvs.Add(new Vector2(u1, v0));
            triangles.Add(i); triangles.Add(i + 1); triangles.Add(i + 3);
            triangles.Add(i + 1); triangles.Add(i + 2); triangles.Add(i + 3);
        }

        public void AddCylinder(Vector3 baseCenter, float radius, float height, int segments = 10, float topRadius = -1f, bool cap = true)
        {
            if (topRadius < 0f) topRadius = radius;
            for (int s = 0; s < segments; s++)
            {
                float a0 = s * Mathf.PI * 2f / segments, a1 = (s + 1) * Mathf.PI * 2f / segments;
                Vector3 d0 = new Vector3(Mathf.Cos(a0), 0, Mathf.Sin(a0)), d1 = new Vector3(Mathf.Cos(a1), 0, Mathf.Sin(a1));
                Vector3 b0 = baseCenter + d0 * radius, b1 = baseCenter + d1 * radius;
                Vector3 t0 = baseCenter + d0 * topRadius + Vector3.up * height, t1 = baseCenter + d1 * topRadius + Vector3.up * height;
                if (topRadius > 0.001f)
                    AddQuad(b0, t0, t1, b1);
                else
                    AddTriangle(b0, t0, b1);
                if (cap && topRadius > 0.001f)
                    AddTriangle(baseCenter + Vector3.up * height, t1, t0);
            }
        }

        public void AddTriangle(Vector3 a, Vector3 b, Vector3 c)
        {
            Vector3 n = Vector3.Cross(b - a, c - a).normalized;
            int i = vertices.Count;
            vertices.Add(a); vertices.Add(b); vertices.Add(c);
            normals.Add(n); normals.Add(n); normals.Add(n);
            uvs.Add(new Vector2(a.x, a.z) * 0.1f); uvs.Add(new Vector2(b.x, b.z) * 0.1f); uvs.Add(new Vector2(c.x, c.z) * 0.1f);
            triangles.Add(i); triangles.Add(i + 1); triangles.Add(i + 2);
        }

        /// <summary>Striscia piatta lungo una polilinea (strade, muretti a terra, marciapiedi).</summary>
        /// <param name="uvMondo">UV a 0.16/m come la pavimentazione urbana (le lastre continuano da un pezzo all'altro);
        /// altrimenti 0.1/m. In tutti e due i casi dalle coordinate mondo</param>
        /// <param name="bordo">altezza del bordo verticale lungo i lati e in testa (asfalto steso sopra il resto)</param>
        public void AddRibbon(IList<Vector3> points, float width, float y, bool uvMondo = false, float bordo = 0f)
        {
            // UV sempre dalle coordinate mondo: ai giunti e agli incroci le strisce si sovrappongono alla stessa
            // quota, e con UV per tratto si vedevano due texture una sull'altra (giunte oblique, sfarfallio)
            float scala = uvMondo ? 0.16f : 0.1f, hw = width * 0.5f;
            Vector3 d = Vector3.down * bordo;
            bool primo = true;
            Vector3 dirPrima = Vector3.zero;
            for (int i = 0; i < points.Count - 1; i++)
            {
                Vector3 a = points[i], b = points[i + 1];
                a.y = y; b.y = y;
                Vector3 dir = (b - a);
                if (dir.sqrMagnitude < 0.0001f) continue;
                dir.Normalize();
                Vector3 side = Vector3.Cross(Vector3.up, dir) * hw;
                int v = vertices.Count;
                AddQuad(a - side, b - side, b + side, a + side, 0.1f);
                if (bordo > 0f)
                {
                    AddQuad(a + side, b + side, b + side + d, a + side + d, 1f);   // lati
                    AddQuad(b - side, a - side, a - side + d, b - side + d, 1f);
                    if (primo) AddQuad(a - side, a + side, a + side + d, a - side + d, 1f);   // testate
                    if (i == points.Count - 2) AddQuad(b + side, b - side, b - side + d, b + side + d, 1f);
                }
                // giunto con il tratto prima: sul lato esterno della curva resta uno spicchio vuoto, chiuso a punta
                // (fino a 120 gradi di svolta; oltre, smussato). Sul lato interno i due tratti si sovrappongono.
                if (!primo)
                {
                    float giro = Vector3.Cross(dirPrima, dir).y;
                    if (Mathf.Abs(giro) > 0.01f)
                    {
                        float s = giro < 0f ? 1f : -1f;   // lato esterno: +side se si gira a sinistra
                        Vector3 e0 = a + Vector3.Cross(Vector3.up, dirPrima) * (hw * s), e1 = a + side * s;
                        Vector3 bis = (e0 - a) + (e1 - a);
                        float c = bis.magnitude / (2f * hw);   // coseno di mezza svolta
                        if (c >= 0.5f)
                        {
                            Vector3 punta = a + bis / bis.magnitude * (hw / c);
                            Spicchio(a, e0, punta); Spicchio(a, punta, e1);
                            if (bordo > 0f) { Fianco(e0, punta, d, s); Fianco(punta, e1, d, s); }
                        }
                        else
                        {
                            Spicchio(a, e0, e1);
                            if (bordo > 0f) Fianco(e0, e1, d, s);
                        }
                    }
                }
                for (int k = v; k < vertices.Count; k++)
                    if (normals[k].y > 0.9f) uvs[k] = new Vector2(vertices[k].x, vertices[k].z) * scala;
                primo = false;
                dirPrima = dir;
            }
        }

        /// <summary>Disco piano a terra (UV dalle coordinate mondo, come AddRibbon): chiude lo spicchio dove due vie si uniscono
        /// ad angolo per la testa, ognuna con la sua striscia.</summary>
        public void AddDisc(Vector3 c, float r, float y, bool uvMondo = false, int seg = 12)
        {
            c.y = y;
            int v = vertices.Count;
            for (int k = 0; k < seg; k++)
            {
                float a0 = k * Mathf.PI * 2f / seg, a1 = (k + 1) * Mathf.PI * 2f / seg;
                Spicchio(c, c + new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)) * r, c + new Vector3(Mathf.Cos(a1), 0f, Mathf.Sin(a1)) * r);
            }
            for (int k = v; uvMondo && k < vertices.Count; k++) uvs[k] = new Vector2(vertices[k].x, vertices[k].z) * 0.16f;
        }

        /// <summary>Triangolo piano rivolto in su, qualunque sia l'ordine dei vertici.</summary>
        void Spicchio(Vector3 a, Vector3 b, Vector3 c)
        {
            if (Vector3.Cross(b - a, c - a).y < 0f) AddTriangle(a, c, b); else AddTriangle(a, b, c);
        }

        /// <summary>Bordo verticale lungo e0-e1 (nel verso di marcia), rivolto verso l'esterno della striscia.</summary>
        void Fianco(Vector3 e0, Vector3 e1, Vector3 giu, float lato)
        {
            if (lato > 0f) AddQuad(e0, e1, e1 + giu, e0 + giu, 1f); else AddQuad(e1, e0, e0 + giu, e1 + giu, 1f);
        }

        /// <summary>
        /// Striscia di vernice lungo una linea, spostata di lato di 'offset': tratti lunghi 'on' ogni 'on+off' m
        /// (off = 0: continua). salta(p) = true dove non si dipinge (incroci).
        /// </summary>
        public void AddDashes(IList<Vector3> points, float offset, float width, float y, float on, float off, System.Func<Vector3, bool> salta = null)
        {
            float fase = 0f;   // metri percorsi nel ciclo tratto+vuoto, continua tra un segmento e l'altro
            for (int i = 0; i < points.Count - 1; i++)
            {
                Vector3 a = points[i], b = points[i + 1];
                a.y = b.y = y;
                Vector3 d = b - a;
                float len = d.magnitude;
                if (len < 0.01f) continue;
                d /= len;
                Vector3 lato = Vector3.Cross(Vector3.up, d);
                a += lato * offset; b += lato * offset;
                Vector3 side = lato * (width * 0.5f);
                float t = 0f;
                if (off <= 0f)
                {
                    // riga continua: si controlla metro per metro, e si interrompe davanti agli incroci
                    float da = -1f;
                    for (; t < len; t += 1f)
                    {
                        if (salta != null && salta(a + d * Mathf.Min(t + 0.5f, len)))
                        {
                            if (da >= 0f) AddQuad(a + d * da - side, a + d * t - side, a + d * t + side, a + d * da + side, 0.1f);
                            da = -1f;
                        }
                        else if (da < 0f) da = t;
                    }
                    if (da >= 0f) AddQuad(a + d * da - side, b - side, b + side, a + d * da + side, 0.1f);
                    continue;
                }
                float passo = on + off;
                while (t < len)
                {
                    float inCiclo = fase % passo;
                    float fine = inCiclo < on ? Mathf.Min(len, t + on - inCiclo) : Mathf.Min(len, t + passo - inCiclo);
                    fine = Mathf.Max(fine, Mathf.Min(len, t + 0.01f));   // si avanza sempre: con vuoti di pochi millimetri l'arrotondamento bloccava il ciclo
                    if (inCiclo < on)
                    {
                        Vector3 p0 = a + d * t, p1 = a + d * fine;
                        if (fine - t > 0.05f && (salta == null || !salta((p0 + p1) * 0.5f)))
                            AddQuad(p0 - side, p1 - side, p1 + side, p0 + side, 0.1f);
                    }
                    fase += fine - t;
                    t = fine;
                }
            }
        }

        public Mesh ToMesh(string name)
        {
            var mesh = new Mesh { name = name };
            if (vertices.Count > 65000)
                mesh.indexFormat = IndexFormat.UInt32;
            mesh.SetVertices(vertices);
            mesh.SetNormals(normals);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(triangles, 0);
            mesh.RecalculateBounds();
            return mesh;
        }
    }

    /// <summary>Un MeshBuilder per materiale; quando si svuota crea un GameObject per ogni zona di TileSize metri.</summary>
    public class MeshBatcher
    {
        readonly Transform m_parent;
        readonly string m_name;
        /// <summary>Balconi, persiane, cornicioni: la telecamera li disegna solo da vicino (vedi SalentoBootstrap).</summary>
        public const int LayerDettagli = 30;
        public static float DistanzaDettagli => Salento.Core.Cellulare.Dettagli;   // 320 m; sul telefono 200

        // ---- case da lontano: misurato a Lecce il 13/12/2026, 149 materiali = 1700 pezzetti da 50 triangoli nel campo visivo.
        /// <summary>Se vero, per ogni zona nasce anche un pezzo unico a tinte piatte che oltre DistanzaDettagli prende
        /// il posto dei pezzi veri (uno per materiale). Le collisioni restano sui pezzi veri.</summary>
        public bool Lontano;
        class Zona
        {
            public readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>();
            public readonly List<Color32> c = new List<Color32>();
            public readonly List<int> t = new List<int>();
            public readonly List<Renderer> vicini = new List<Renderer>();
        }
        readonly Dictionary<Vector2Int, Zona> m_zone = new Dictionary<Vector2Int, Zona>();
        static readonly Dictionary<Material, Color32> s_tinte = new Dictionary<Material, Color32>();
        static Material s_matLontano;
        static Texture2D s_px;

        /// <summary>Tinta media di un materiale: colore per il livello più piccolo della texture.</summary>
        static Color32 Tinta(Material m)
        {
            if (s_tinte.TryGetValue(m, out var c)) return c;
            Color col = m.HasProperty("_Color") ? m.color : Color.white;
            var tex = m.HasProperty("_MainTex") ? m.mainTexture : null;
            if (tex != null)
            {
                if (s_px == null) s_px = new Texture2D(1, 1, TextureFormat.RGBA32, false);
                var rt = RenderTexture.GetTemporary(1, 1, 0);
                var prima = RenderTexture.active;
                Graphics.Blit(tex, rt);
                RenderTexture.active = rt;
                s_px.ReadPixels(new Rect(0, 0, 1, 1), 0, 0);
                RenderTexture.active = prima;
                RenderTexture.ReleaseTemporary(rt);
                Color p = s_px.GetPixel(0, 0); p.a = 1f;
                col *= p;
            }
            if (QualitySettings.activeColorSpace == ColorSpace.Linear) col = col.linear;
            c = col;
            s_tinte[m] = c;
            return c;
        }

        void Accoda(Vector2Int key, Material mat, MeshBuilder b, Renderer vicino)
        {
            if (!m_zone.TryGetValue(key, out var z)) m_zone[key] = z = new Zona();
            int da = z.v.Count;
            Color32 tinta = Tinta(mat);
            z.v.AddRange(b.vertices); z.n.AddRange(b.normals);
            for (int i = 0; i < b.vertices.Count; i++) z.c.Add(tinta);
            foreach (int i in b.triangles) z.t.Add(da + i);
            z.vicini.Add(vicino);
        }

        void EmettiLontani()
        {
            if (m_zone.Count == 0) return;
            if (s_matLontano == null) s_matLontano = new Material(Resources.Load<Shader>("Salento/Lontano")) { name = "lontano" };
            foreach (var kv in m_zone)
            {
                var z = kv.Value;
                var go = new GameObject($"Lontano_{kv.Key.x}_{kv.Key.y}");
                go.transform.SetParent(m_parent, false);
                go.isStatic = true;
                var mesh = new Mesh { name = go.name };
                if (z.v.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                mesh.SetVertices(z.v); mesh.SetNormals(z.n); mesh.SetColors(z.c); mesh.SetTriangles(z.t, 0);
                mesh.UploadMeshData(true);
                Meshes.Add(mesh);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = s_matLontano;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                mr.receiveShadows = false;
                var lg = go.AddComponent<LODGroup>();
                lg.SetLODs(new[] { new LOD(0.5f, z.vicini.ToArray()), new LOD(0.0005f, new Renderer[] { mr }) });
                lg.RecalculateBounds();
                // Unity cambia livello per altezza sullo schermo: questa è l'altezza della zona vista da DistanzaDettagli (campo visivo 60°)
                float soglia = Mathf.Clamp(lg.size * QualitySettings.lodBias / (DistanzaDettagli * 1.1547f), 0.02f, 0.95f);
                lg.SetLODs(new[] { new LOD(soglia, z.vicini.ToArray()), new LOD(0.0005f, new Renderer[] { mr }) });
            }
            m_zone.Clear();
        }
        readonly bool m_addCollider;
        readonly Dictionary<Material, MeshBuilder> m_builders = new Dictionary<Material, MeshBuilder>();
        int m_chunkCounter;

        /// <summary>Oltre questa soglia un materiale si svuota (diviso per zone): tiene bassa la RAM durante la generazione.
        /// Più è alta, meno pezzi per zona.</summary>
        public const int MaxVerticesPerChunk = 120000;   // 500k: liste da decine di MB per materiale, la memoria .NET restava gonfia

        public bool HasCollider => m_addCollider;
        /// <summary>Mesh create da questo batcher (da distruggere a mano: Destroy del GameObject non le libera).</summary>
        public readonly List<Mesh> Meshes = new List<Mesh>();

        public MeshBatcher(Transform parent, string name, bool addCollider, float tileSize = TileSize)
        {
            m_tile = tileSize;
            m_parent = parent;
            m_name = name;
            m_addCollider = addCollider;
        }

        // ---- palazzi rigidi: tutta la geometria chiesta fra Ancora e FineAncora si posa a una quota sola
        static float s_ancora = float.NaN;
        static readonly List<MeshBuilder> s_ancorati = new List<MeshBuilder>();

        /// <summary>Da qui a FineAncora la geometria presa con Get (di qualunque batcher) resta rigida: piani, finestre e
        /// tetto orizzontali alla quota data; solo i vertici a terra seguono il terreno (Rilievo.Posa).</summary>
        public static void Ancora(float quota) { FineAncora(); s_ancora = quota; }

        /// <summary>Si sta costruendo un palazzo rigido (fra Ancora e FineAncora)?</summary>
        public static bool Ancorato => !float.IsNaN(s_ancora);

        /// <summary>Quota a cui posare un oggetto singolo (porte, finestre, balconi in instancing): quella del palazzo
        /// che si sta costruendo, altrimenti il terreno nel punto.</summary>
        public static float QuotaPosa(float x, float z) => float.IsNaN(s_ancora) ? Rilievo.Quota(x, z) : s_ancora;

        public static void FineAncora()
        {
            foreach (var b in s_ancorati)
            {
                if (b.vertices.Count > b.ancoraDa) b.ancore.Add((b.ancoraDa, b.vertices.Count, s_ancora));
                b.ancoraDa = -1;
            }
            s_ancorati.Clear();
            s_ancora = float.NaN;
        }

        public MeshBuilder Get(Material mat)
        {
            var mb = Prendi(mat);
            if (!float.IsNaN(s_ancora) && mb.ancoraDa < 0) { mb.ancoraDa = mb.vertices.Count; s_ancorati.Add(mb); }
            return mb;
        }

        MeshBuilder Prendi(Material mat)
        {
            if (!m_builders.TryGetValue(mat, out var b))
            {
                b = new MeshBuilder();
                m_builders[mat] = b;
            }
            else if (b.VertexCount > MaxVerticesPerChunk)
            {
                FlushOne(mat, b);
            }
            return b;
        }

        /// <summary>Lato delle zone in cui si divide ogni blocco: mesh piccole così la camera scarta quelle fuori vista
        /// e la NavMesh non le ignora (Unity salta le sorgenti oltre 1e9 m³).</summary>
        public const float TileSize = 1000f;
        /// <summary>Lato delle zone di questo batcher (i paesi usano zone piccole: la NavMesh costruisce ogni suo pezzo
        /// scorrendo tutte le mesh che lo toccano, e una mesh da 1 km la teneva occupata per secondi).</summary>
        readonly float m_tile = TileSize;

        readonly Dictionary<Vector2Int, List<int>> m_tiles = new Dictionary<Vector2Int, List<int>>();
        readonly MeshBuilder m_part = new MeshBuilder();
        int[] m_remap = new int[0], m_stamp = new int[0];
        int m_stampId;

        void FlushOne(Material mat, MeshBuilder b)
        {
            var passi = FlushOnePassi(mat, b);
            while (passi.MoveNext()) { }
        }

        /// <summary>Come FlushOne, ma a pezzi (dopo la posa sul terreno e ogni qualche riquadro): un materiale grande
        /// di Lecce svuotato tutto insieme erano 100 ms fermi.</summary>
        System.Collections.IEnumerator FlushOnePassi(Material mat, MeshBuilder b)
        {
            if (b.VertexCount == 0) yield break;
            // i costruttori lavorano in piano: qui la geometria viene tagliata sulle facce del terreno e alzata alla sua quota
            bool aperta = b.ancoraDa >= 0;   // svuotato a metà di un palazzo: la sua parte già scritta resta ancorata
            if (aperta && b.vertices.Count > b.ancoraDa) b.ancore.Add((b.ancoraDa, b.vertices.Count, s_ancora));
            if (aperta) b.ancoraDa = 0;
            if (!b.posata) { Rilievo.Posa(b); yield return null; }
            var v = b.vertices; var t = b.triangles;
            foreach (var l in m_tiles.Values) l.Clear();
            for (int i = 0; i < t.Count; i += 3)
            {
                Vector3 c = (v[t[i]] + v[t[i + 1]] + v[t[i + 2]]) / 3f;
                var key = new Vector2Int(Mathf.FloorToInt(c.x / m_tile), Mathf.FloorToInt(c.z / m_tile));
                if (!m_tiles.TryGetValue(key, out var list)) m_tiles[key] = list = new List<int>();
                list.Add(i);
            }
            if (m_remap.Length < v.Count) { m_remap = new int[v.Count]; m_stamp = new int[v.Count]; }
            int emessi = 0;
            foreach (var zona in m_tiles)
            {
                var list = zona.Value;
                if (list.Count == 0) continue;
                if ((++emessi & 3) == 0) yield return null;
                m_part.Clear();
                m_stampId++;
                foreach (int i in list)
                    for (int k = 0; k < 3; k++)
                    {
                        int idx = t[i + k];
                        if (m_stamp[idx] != m_stampId)
                        {
                            m_stamp[idx] = m_stampId;
                            m_remap[idx] = m_part.vertices.Count;
                            m_part.vertices.Add(v[idx]); m_part.normals.Add(b.normals[idx]); m_part.uvs.Add(b.uvs[idx]);
                        }
                        m_part.triangles.Add(m_remap[idx]);
                    }
                var mr = Emit(mat, m_part);
                // i condomini restano veri anche da lontano: una torre a tinta piatta, senza finestre, si nota da tutto il paese
                if (Lontano && !mat.name.Contains("palazzo_")) Accoda(zona.Key, mat, m_part, mr);
            }
            b.Clear();
        }

        /// <summary>Collider pronto appena svuotato, senza la coda di BakePendingColliders: solo per blocchi piccoli creati in gioco.</summary>
        public bool Subito;
        /// <summary>Con Subito: tiene la mesh anche in RAM. Serve ai pezzi che si spengono e si riaccendono (CambiLuogo): riaccesi,
        /// il collider può doverla rileggere.</summary>
        public bool Leggibile;

        MeshRenderer Emit(Material mat, MeshBuilder b)
        {
            var go = new GameObject($"{m_name}_{mat.name}_{m_chunkCounter++}");
            go.transform.SetParent(m_parent, false);
            if (m_name == "Dettagli") go.layer = LayerDettagli;
            go.isStatic = true;
            var mesh = b.ToMesh(go.name);
            Meshes.Add(mesh);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            if (m_addCollider && Subito)
                AddBakedCollider(go, mesh, Leggibile);
            else if (m_addCollider)
                s_pendingColliders.Add((go, mesh));   // il collider arriva in BakePendingColliders, calcolato in parallelo
            else
                mesh.UploadMeshData(true);   // senza collider nessuno la rilegge: via la copia in RAM, resta solo sulla GPU
            return mr;
        }

        /// <summary>Come Flush, un materiale per passo (costruzione a fette).</summary>
        public System.Collections.IEnumerator FlushSteps()
        {
            foreach (var kv in new List<KeyValuePair<Material, MeshBuilder>>(m_builders))
            {
                yield return FlushOnePassi(kv.Key, kv.Value);
                yield return null;
            }
            EmettiLontani();
        }

        public void Flush()
        {
            foreach (var kv in m_builders)
                FlushOne(kv.Key, kv.Value);
            EmettiLontani();
        }

        static readonly List<(GameObject go, Mesh mesh)> s_pendingColliders = new List<(GameObject, Mesh)>();

        /// <summary>Una mesh che serve solo a sbatterci contro: il suo collider arriva col prossimo BakePendingColliders.</summary>
        public void AccodaCollider(GameObject go, Mesh mesh)
        {
            Meshes.Add(mesh);
            s_pendingColliders.Add((go, mesh));
        }

        struct BakeJob : IJobParallelFor
        {
            [ReadOnly] public NativeArray<EntityId> meshIds;
            public void Execute(int i) => Physics.BakeMesh(meshIds[i], false);
        }

        /// <summary>Aggiunge i collider di tutti i blocchi creati finora. La parte lenta (il "cooking" PhysX)
        /// gira su tutti i core con Physics.BakeMesh; poi MeshCollider trova la mesh già pronta.
        /// Da chiamare a fine generazione: prima di allora i blocchi non hanno collisioni.</summary>
        /// <summary>Collider dalla mesh già cotta, poi via la copia della mesh in RAM: la fisica tiene i suoi dati,
        /// il disegno quelli sulla scheda video (prima ogni muro stava tre volte in memoria).</summary>
        public static void AddBakedCollider(GameObject go, Mesh mesh, bool leggibile = false)
        {
            go.AddComponent<MeshCollider>().sharedMesh = mesh;
            if (Application.isPlaying && !leggibile) mesh.UploadMeshData(true);
        }

        /// <summary>Come BakePendingColliders, ma senza fermare il gioco: il calcolo gira sui core mentre i fotogrammi vanno avanti.</summary>
        public static System.Collections.IEnumerator BakePendingCollidersSteps()
        {
            if (s_pendingColliders.Count == 0) yield break;
            var mine = new List<(GameObject go, Mesh mesh)>(s_pendingColliders);
            s_pendingColliders.Clear();
            var ids = new NativeArray<EntityId>(mine.Count, Allocator.Persistent);
            for (int i = 0; i < ids.Length; i++) ids[i] = mine[i].mesh.GetEntityId();
            var h = new BakeJob { meshIds = ids }.Schedule(ids.Length, 1);
            JobHandle.ScheduleBatchedJobs();
            while (!h.IsCompleted) yield return SalentoWorld.NextFrame;
            h.Complete();
            ids.Dispose();
            for (int i = 0; i < mine.Count; i++)
            {
                if (mine[i].go != null) AddBakedCollider(mine[i].go, mine[i].mesh);
                // pochi per fotogramma: 7000 muri diventati solidi tutti insieme fermavano la fisica per 0,6 s (Lecce, 13/12/2026)
                if (i % 150 == 149) yield return SalentoWorld.NextFrame;
            }
        }

        public static void BakePendingColliders()
        {
            if (s_pendingColliders.Count == 0) return;
            var ids = new NativeArray<EntityId>(s_pendingColliders.Count, Allocator.TempJob);
            for (int i = 0; i < ids.Length; i++) ids[i] = s_pendingColliders[i].mesh.GetEntityId();
            new BakeJob { meshIds = ids }.Schedule(ids.Length, 1).Complete();
            ids.Dispose();
            foreach (var (go, mesh) in s_pendingColliders)
                if (go != null) AddBakedCollider(go, mesh);
            s_pendingColliders.Clear();
        }
    }
}
