using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Il "piccolo" della campagna: ciuffi d'erba secca, cespugli e sassi, scelti secondo l'uso del suolo
    /// (tanti sassi sulla roccia, cespugli nella macchia, ciuffi negli incolti e fra gli ulivi).
    /// Esistono solo attorno alla camera: celle da 32 m create e buttate mentre ci si sposta, sempre uguali
    /// (il caso dipende dalla cella), disegnate in instancing. Le stesse celle tengono i collider dei massi e dei
    /// tronchi di tutti gli alberi (<see cref="AddTronco"/>): fuori da lì non li può toccare nessuno. Erba, sassi
    /// piccoli e cespugli si attraversano.
    /// </summary>
    // ponytail: forme low-poly generate qui; modelli veri quando servono
    public class DettagliCampagna : MonoBehaviour
    {
        const float Cella = 32f;
        const int Raggio = 4;            // celle attorno alla camera (4 = ~140 m)
        const int Punti = 96;            // tentativi per cella
        const int NuovePerFrame = 4;

        enum Tipo { Ciuffo, CespuglioVerde, CespuglioSecco, Sasso, Masso, N }

        SalentoWorld m_world;
        readonly Mesh[] m_mesh = new Mesh[(int)Tipo.N];
        readonly Material[] m_mat = new Material[(int)Tipo.N];
        readonly List<Matrix4x4>[] m_tutti = new List<Matrix4x4>[(int)Tipo.N];
        readonly Dictionary<Vector2Int, List<(Tipo tipo, Matrix4x4 m)>> m_celle = new Dictionary<Vector2Int, List<(Tipo, Matrix4x4)>>();
        readonly List<Vector2Int> m_via = new List<Vector2Int>();
        bool m_cambiato;

        // tronchi di tutta la mappa per cella (piede, raggio, altezza, paese che li ha messi); collider solo nelle celle vive
        static readonly Dictionary<Vector2Int, List<(Vector3 piede, float r, float h, int owner)>> s_tronchi = new Dictionary<Vector2Int, List<(Vector3, float, float, int)>>();
        static DettagliCampagna s_inst;
        readonly Dictionary<Vector2Int, GameObject> m_solidi = new Dictionary<Vector2Int, GameObject>();

        static Vector2Int CellaDi(Vector3 p) => new Vector2Int(Mathf.FloorToInt(p.x / Cella), Mathf.FloorToInt(p.z / Cella));

        /// <summary>Un tronco solido: capsula verticale dal piede (alla quota vera).</summary>
        public static void AddTronco(Vector3 piede, float raggio, float altezza)
        {
            if (!Application.isPlaying) return;
            var k = CellaDi(piede);
            if (!s_tronchi.TryGetValue(k, out var l)) s_tronchi[k] = l = new List<(Vector3, float, float, int)>();
            l.Add((piede, raggio, altezza, PropInstancer.Owner));
            if (s_inst != null) s_inst.Butta(k);   // cella già viva (paese caricato dopo): si rifà
        }

        /// <summary>Via i tronchi di un paese scaricato.</summary>
        public static void TogliTronchi(int owner)
        {
            foreach (var kv in s_tronchi)
                if (kv.Value.RemoveAll(t => t.owner == owner) > 0 && s_inst != null) s_inst.Butta(kv.Key);
        }

        /// <summary>Rifà le celle vive: è cambiato quello che cresce in un paese (Natura.cs).</summary>
        public static void Rifai()
        {
            if (s_inst != null) foreach (var k in new List<Vector2Int>(s_inst.m_celle.Keys)) s_inst.Butta(k);
        }

        void Butta(Vector2Int k)
        {
            if (!m_celle.Remove(k)) return;
            m_cambiato = true;
            if (m_solidi.TryGetValue(k, out var go)) { Destroy(go); m_solidi.Remove(k); }
        }

        void OnDestroy() { if (s_inst == this) { s_inst = null; s_tronchi.Clear(); } }

        void Solidi(Vector2Int k, List<(Tipo tipo, Matrix4x4 m)> cose)
        {
            GameObject go = null;
            GameObject Oggetto()
            {
                if (go != null) return go;
                go = new GameObject("Campagna solidi");
                go.transform.SetParent(transform, false);
                go.transform.position = Vector3.zero;
                return m_solidi[k] = go;
            }
            if (s_tronchi.TryGetValue(k, out var tronchi))
                foreach (var t in tronchi)
                {
                    var c = Oggetto().AddComponent<CapsuleCollider>();
                    c.radius = t.r; c.height = t.h;
                    c.center = t.piede + Vector3.up * (t.h * 0.5f - t.r);   // la punta tonda di sotto è interrata
                }
            foreach (var (tipo, m) in cose)
                if (tipo == Tipo.Masso)
                {
                    var c = Oggetto().AddComponent<SphereCollider>();
                    c.radius = 0.48f * m.lossyScale.x;
                    c.center = m.GetColumn(3);
                }
        }

        public void Init(SalentoWorld world, SalentoMaterials m)
        {
            m_world = world;
            s_inst = this;
            var rng = new System.Random(11);
            m_mesh[(int)Tipo.Ciuffo] = Ciuffo(rng);
            m_mesh[(int)Tipo.CespuglioVerde] = Blob("cespuglio", rng, 3, 0.75f);
            m_mesh[(int)Tipo.CespuglioSecco] = m_mesh[(int)Tipo.CespuglioVerde];
            m_mesh[(int)Tipo.Sasso] = Blob("sasso", rng, 1, 0.55f, 1);    // 80 facce
            m_mesh[(int)Tipo.Masso] = Blob("masso", rng, 2, 0.6f, 2);     // 320 facce per lobo
            m_mat[(int)Tipo.Ciuffo] = m.Get("ciuffo_erba", new Color32(128, 118, 74, 255), 0.05f);
            m_mat[(int)Tipo.CespuglioVerde] = m.Get("cespuglio_verde", new Color32(78, 98, 58, 255), 0.05f);
            m_mat[(int)Tipo.CespuglioSecco] = m.Get("cespuglio_secco", new Color32(108, 106, 68, 255), 0.05f);
            m_mat[(int)Tipo.Sasso] = m_mat[(int)Tipo.Masso] = m.Get("sasso", new Color32(196, 186, 168, 255), 0.05f);   // calcare chiaro
            for (int i = 0; i < m_tutti.Length; i++) { m_tutti[i] = new List<Matrix4x4>(); m_mat[i].enableInstancing = true; }
        }

        void Update()
        {
            var cam = Camera.main;
            if (cam == null || m_world == null || !m_world.IsBuilt) return;
            Vector3 cp = cam.transform.position;
            var qui = CellaDi(cp);

            m_via.Clear();
            foreach (var k in m_celle.Keys)
                if (Mathf.Abs(k.x - qui.x) > Raggio + 1 || Mathf.Abs(k.y - qui.y) > Raggio + 1) m_via.Add(k);
            foreach (var k in m_via) Butta(k);

            // le celle più vicine per prime, poche per frame
            int nuove = 0;
            for (int r = 0; r <= Raggio && nuove < NuovePerFrame; r++)
                for (int dz = -r; dz <= r && nuove < NuovePerFrame; dz++)
                    for (int dx = -r; dx <= r && nuove < NuovePerFrame; dx++)
                    {
                        if (Mathf.Max(Mathf.Abs(dx), Mathf.Abs(dz)) != r) continue;
                        var k = new Vector2Int(qui.x + dx, qui.y + dz);
                        if (m_celle.ContainsKey(k)) continue;
                        Solidi(k, m_celle[k] = Riempi(k));
                        nuove++;
                        m_cambiato = true;
                    }

            if (m_cambiato)
            {
                m_cambiato = false;
                foreach (var l in m_tutti) l.Clear();
                foreach (var cella in m_celle.Values)
                    foreach (var (tipo, m) in cella) m_tutti[(int)tipo].Add(m);
            }
            for (int i = 0; i < m_tutti.Length; i++)
            {
                var l = m_tutti[i];
                if (l.Count == 0) continue;
                var rp = new RenderParams(m_mat[i])
                {
                    worldBounds = new Bounds(cp, Vector3.one * (Cella * (Raggio + 2) * 2f)),
                    shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off,
                    receiveShadows = true,
                };
                for (int s = 0; s < l.Count; s += 1023)
                    Graphics.RenderMeshInstanced(rp, m_mesh[i], 0, l, Mathf.Min(1023, l.Count - s), s);
            }
        }

        List<(Tipo, Matrix4x4)> Riempi(Vector2Int k)
        {
            var l = new List<(Tipo, Matrix4x4)>();
            var c2 = new Vector2((k.x + 0.5f) * Cella, (k.y + 0.5f) * Cella);
            bool paese = m_world.IsInsideAnyTown(c2, Cella);   // nei paesi (e a ridosso) solo dove c'è il verde vero di Natura.cs
            bool vicinoStrada = m_world.DistanceToNearestRoad(c2, out _) < Cella + 8f;
            bool vicinoLuogo = m_world.LuogoVicino(c2, Cella);
            var rng = new System.Random(k.x * 73856093 ^ k.y * 19349663);
            for (int i = 0; i < Punti; i++)
            {
                float x = (k.x + (float)rng.NextDouble()) * Cella, z = (k.y + (float)rng.NextDouble()) * Cella;
                float r = (float)rng.NextDouble(), r2 = (float)rng.NextDouble(), giro = (float)rng.NextDouble() * 360f;
                // quanto di ciuffi, cespugli, sassi e massi per questo suolo (il resto: niente)
                float ciuffi, cespugli, sassi, massi = 0.02f;
                int classe = paese ? Natura.NelPaese(x, z) : Suolo.Classe(x, z);
                if (paese && classe == 0) continue;
                switch (classe)
                {
                    case Suolo.Coltura: ciuffi = 0.3f; cespugli = 0.03f; sassi = 0.1f; break;
                    case Suolo.Incolto: ciuffi = 0.45f; cespugli = 0.22f; sassi = 0.14f; massi = 0.05f; break;
                    case Suolo.Macchia: ciuffi = 0.2f; cespugli = 0.5f; sassi = 0.12f; massi = 0.06f; break;
                    case Suolo.Pineta: ciuffi = 0.12f; cespugli = 0.2f; sassi = 0.05f; break;
                    case Suolo.Spiaggia: ciuffi = 0.6f; cespugli = 0.14f; sassi = 0.03f; massi = 0f; break;
                    case Suolo.Roccia: ciuffi = 0.08f; cespugli = 0.1f; sassi = 0.4f; massi = 0.25f; break;
                    default: ciuffi = 0.28f; cespugli = 0.1f; sassi = 0.1f; break;
                }
                Tipo tipo; float scala;
                if (r < ciuffi) { tipo = Tipo.Ciuffo; scala = 0.7f + r2 * 0.9f; }
                else if ((r -= ciuffi) < cespugli) { tipo = r2 < 0.55f ? Tipo.CespuglioVerde : Tipo.CespuglioSecco; scala = 0.5f + r2 * 1.1f; }
                else if ((r -= cespugli) < sassi) { tipo = Tipo.Sasso; scala = 0.25f + r2 * 0.5f; }
                else if ((r -= sassi) < massi) { tipo = Tipo.Masso; scala = 0.7f + r2 * 0.9f; }
                else continue;
                var p = new Vector3(x, 0, z);
                var p2 = new Vector2(x, z);
                if (!m_world.IsOnLand(p) || (vicinoStrada && m_world.DistanceToNearestRoad(p2, out _) < (paese ? 4.5f : 7f)) || (vicinoLuogo && m_world.IsInsidePoiClearance(p2, 2f))) continue;
                if (tipo != Tipo.Ciuffo && Confine.Occupato(p2, 0.5f)) continue;      // cespugli e massi in mezzo a pannelli, muri e canali
                if (paese && tipo != Tipo.Ciuffo && !Rilievo.StessoPiano(x, z, Rilievo.Strato(x, z), scala)) continue;   // sul filo di un muro
                p.y = Rilievo.Quota(x, z);
                // sulla sabbia niente, sulla duna ciuffi d'erba e cuscini bassi (Spiagge.cs), alla quota della duna
                if (Spiagge.Leggi(x, z, out var sabbia))
                {
                    if (tipo == Tipo.Masso || r2 > sabbia.erba * 1.2f || sabbia.acqua < 9f) continue;
                    if (tipo == Tipo.CespuglioVerde || tipo == Tipo.CespuglioSecco) scala *= 0.6f;
                    p.y = Mathf.Max(p.y, sabbia.y);
                }
                l.Add((tipo, Matrix4x4.TRS(p, Quaternion.Euler(0, giro, 0), new Vector3(scala, scala * (0.8f + r2 * 0.4f), scala))));
            }
            return l;
        }

        // ---- forme

        /// <summary>Uno o più icosaedri deformati e schiacciati, a facce piatte: sasso (1), masso (2), cespuglio (3).</summary>
        /// <param name="suddivisioni">ogni passo divide ogni faccia in quattro (20, 80, 320 facce): rocce meno spigolose</param>
        static Mesh Blob(string nome, System.Random rng, int lobi, float schiaccia, int suddivisioni = 0)
        {
            float t = (1f + Mathf.Sqrt(5f)) * 0.5f;
            var ico = new[] { new Vector3(-1, t, 0), new Vector3(1, t, 0), new Vector3(-1, -t, 0), new Vector3(1, -t, 0), new Vector3(0, -1, t), new Vector3(0, 1, t),
                new Vector3(0, -1, -t), new Vector3(0, 1, -t), new Vector3(t, 0, -1), new Vector3(t, 0, 1), new Vector3(-t, 0, -1), new Vector3(-t, 0, 1) };
            var facce0 = new[] { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 };
            // sfera di partenza: icosaedro, poi ogni faccia in quattro con i punti di mezzo riportati sulla sfera
            var sfera = new List<Vector3>(); foreach (var p in ico) sfera.Add(p.normalized);
            var facce = new List<int>(facce0);
            for (int s = 0; s < suddivisioni; s++)
            {
                var mezzi = new Dictionary<long, int>();
                System.Func<int, int, int> mezzo = (a, b) =>
                {
                    long k = a < b ? ((long)a << 32) | (uint)b : ((long)b << 32) | (uint)a;
                    if (!mezzi.TryGetValue(k, out int i)) { mezzi[k] = i = sfera.Count; sfera.Add(((sfera[a] + sfera[b]) * 0.5f).normalized); }
                    return i;
                };
                var nuove = new List<int>(facce.Count * 4);
                for (int f = 0; f < facce.Count; f += 3)
                {
                    int a = facce[f], b = facce[f + 1], c = facce[f + 2], ab = mezzo(a, b), bc = mezzo(b, c), ca = mezzo(c, a);
                    nuove.AddRange(new[] { a, ab, ca, b, bc, ab, c, ca, bc, ab, bc, ca });
                }
                facce = nuove;
            }
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            for (int lobo = 0; lobo < lobi; lobo++)
            {
                float raggio = lobo == 0 ? 0.5f : 0.3f + (float)rng.NextDouble() * 0.15f;
                var centro = lobo == 0 ? Vector3.zero : Quaternion.Euler(0, lobo * 137f, 0) * new Vector3(0.35f, 0, 0);
                // forma larga: tre gobbe a caso che spostano interi lati; poi il dettaglio punto per punto, più fine se i punti sono tanti
                var gobbe = new Vector3[3];
                for (int g = 0; g < 3; g++) gobbe[g] = new Vector3((float)rng.NextDouble() - 0.5f, (float)rng.NextDouble() - 0.5f, (float)rng.NextDouble() - 0.5f).normalized;
                float ruvido = suddivisioni == 0 ? 0.45f : 0.22f / suddivisioni;
                var pts = new Vector3[sfera.Count];
                for (int i = 0; i < pts.Length; i++)
                {
                    float largo = 1f;
                    if (suddivisioni > 0) foreach (var g in gobbe) largo += 0.16f * Mathf.Max(0f, Vector3.Dot(sfera[i], g));
                    Vector3 d = sfera[i] * raggio * largo * (suddivisioni == 0 ? 0.72f : 0.86f) * (1f + (float)rng.NextDouble() * ruvido);
                    d.y = d.y * schiaccia + raggio * schiaccia * 0.6f;   // appoggiato a terra, un po' affondato
                    pts[i] = centro + d;
                }
                for (int f = 0; f < facce.Count; f += 3)
                {
                    Vector3 a = pts[facce[f]], b = pts[facce[f + 1]], c = pts[facce[f + 2]];
                    Vector3 nn = Vector3.Cross(b - a, c - a).normalized;
                    int o = v.Count;
                    v.Add(a); v.Add(b); v.Add(c); n.Add(nn); n.Add(nn); n.Add(nn);
                    uv.Add(new Vector2(a.x + a.y, a.z + a.y)); uv.Add(new Vector2(b.x + b.y, b.z + b.y)); uv.Add(new Vector2(c.x + c.y, c.z + c.y));
                    tri.Add(o); tri.Add(o + 1); tri.Add(o + 2);
                }
            }
            var m = new Mesh { name = nome };
            m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            m.RecalculateBounds();
            return m;
        }

        /// <summary>Ciuffo d'erba: fili a triangolo aperti a ventaglio, visibili dai due lati, illuminati come il suolo.</summary>
        static Mesh Ciuffo(System.Random rng)
        {
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            for (int i = 0; i < 9; i++)
            {
                float a = i * 40f + (float)rng.NextDouble() * 25f, h = 0.28f + (float)rng.NextDouble() * 0.3f, fuori = 0.05f + (float)rng.NextDouble() * 0.2f;
                var q = Quaternion.Euler(0, a, 0);
                Vector3 piede = q * new Vector3(0, 0, 0.04f + (float)rng.NextDouble() * 0.1f), lato = q * new Vector3(0.035f, 0, 0);
                Vector3 punta = piede + q * new Vector3(0, h, fuori);
                int o = v.Count;
                v.Add(piede - lato); v.Add(piede + lato); v.Add(punta);
                for (int k = 0; k < 3; k++) { n.Add(Vector3.up); uv.Add(Vector2.zero); }
                tri.Add(o); tri.Add(o + 1); tri.Add(o + 2);
                tri.Add(o); tri.Add(o + 2); tri.Add(o + 1);
            }
            var m = new Mesh { name = "ciuffo" };
            m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            m.RecalculateBounds();
            return m;
        }
    }
}
