using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Rilievo del Salento: la quota del terreno in ogni punto della mappa, da Resources/Salento/rilievo.bytes
    /// (griglia di quote vere generata da Tools/genera_rilievo.py).
    ///
    /// Il terreno è fatto di facce piane: ogni cella della griglia (25 m) è divisa in due triangoli lungo la
    /// diagonale sud-ovest / nord-est. Tutti i costruttori del mondo lavorano "in piano" (y = altezza dal suolo) e
    /// la geometria viene posata sul terreno alla fine (<see cref="Posa"/>, chiamata da MeshBatcher): i triangoli
    /// vengono tagliati lungo le linee della griglia, così strade, piazze e marciapiedi combaciano col terreno
    /// al millimetro anche in salita. Gli oggetti singoli (modelli, insegne, auto, persone) usano <see cref="Su"/>.
    /// Senza il file delle quote il mondo resta piatto, come prima.
    /// </summary>
    public static class Rilievo
    {
        static float[] s_h;
        static int s_nx, s_nz;
        static float s_x0, s_z0, s_cella = 25f, s_inv = 1f / 25f;

        public static bool Caricato => s_h != null;
        public static float Cella => s_cella;
        public static int Colonne => s_nx;
        public static int Righe => s_nz;
        public static float X0 => s_x0;
        public static float Z0 => s_z0;
        /// <summary>Quota più alta della mappa (m).</summary>
        public static float Massima { get; private set; }

        public static void Load()
        {
            s_h = null;
            Massima = 0f;
            var ta = Resources.Load<TextAsset>("Salento/rilievo");
            if (ta == null) { Debug.LogWarning("[Salento] rilievo.bytes non trovato: mappa in piano (Tools/genera_rilievo.py)"); return; }
            byte[] b = ta.bytes;
            if (b.Length < 24 || b[0] != 'R' || b[1] != 'L' || b[2] != 'V' || b[3] != '1')
            {
                Debug.LogWarning("[Salento] rilievo.bytes non valido: mappa in piano");
                return;
            }
            int nx = System.BitConverter.ToInt32(b, 4), nz = System.BitConverter.ToInt32(b, 8);
            if (nx < 2 || nz < 2 || b.Length < 24 + nx * nz * 2)
            {
                Debug.LogWarning("[Salento] rilievo.bytes troncato: mappa in piano");
                return;
            }
            s_nx = nx; s_nz = nz;
            s_x0 = System.BitConverter.ToSingle(b, 12);
            s_z0 = System.BitConverter.ToSingle(b, 16);
            s_cella = System.BitConverter.ToSingle(b, 20);
            s_inv = 1f / s_cella;
            var h = new float[nx * nz];
            float max = 0f;
            for (int i = 0, o = 24; i < h.Length; i++, o += 2)
            {
                // centimetri; sotto zero solo in mare (serve all'interpolazione sulla riva), la terra non scende sotto 0
                float q = (short)(b[o] | (b[o + 1] << 8)) * 0.01f;
                h[i] = q;
                if (q > max) max = q;
            }
            s_h = h;
            Massima = max;
        }

        /// <summary>Quota del terreno (m) nel punto (x, z) della mappa. Mai sotto zero.</summary>
        public static float Quota(float x, float z)
        {
            if (s_h == null) return 0f;
            float gx = (x - s_x0) * s_inv, gz = (z - s_z0) * s_inv;
            int ix = (int)gx, iz = (int)gz;
            if (gx < 0f) ix = 0; else if (ix > s_nx - 2) ix = s_nx - 2;
            if (gz < 0f) iz = 0; else if (iz > s_nz - 2) iz = s_nz - 2;
            float fx = gx - ix, fz = gz - iz;
            if (fx < 0f) fx = 0f; else if (fx > 1f) fx = 1f;
            if (fz < 0f) fz = 0f; else if (fz > 1f) fz = 1f;
            int i = iz * s_nx + ix;
            float h00 = s_h[i], h11 = s_h[i + s_nx + 1], q;
            if (fx >= fz) { float h10 = s_h[i + 1]; q = h00 + (h10 - h00) * fx + (h11 - h10) * fz; }
            else { float h01 = s_h[i + s_nx]; q = h00 + (h11 - h01) * fx + (h01 - h00) * fz; }
            return q > 0f ? q : 0f;
        }

        public static float Quota(Vector3 p) => Quota(p.x, p.z);

        /// <summary>Spiana il terreno sotto un rettangolo girato (la pianta di un monumento: min e max nel suo sistema,
        /// attorno a centro): i nodi di terra della griglia che toccano la pianta prendono la quota del centro, e la
        /// pendenza riprende nella cella dopo. Va chiamato prima di costruire terra, strade e paesi.
        /// Senza, un modello col pavimento in piano restava per aria da un lato e interrato dall'altro.</summary>
        public static void Spiana(Vector3 centro, Quaternion rot, Vector3 min, Vector3 max)
        {
            if (s_h == null) return;
            float q = Quota(centro.x, centro.z), m = s_cella * 1.45f;   // 1,45 celle: copre ogni cella che tocca la pianta
            float r = new Vector2(Mathf.Max(-min.x, max.x), Mathf.Max(-min.z, max.z)).magnitude + m;
            var inv = Quaternion.Inverse(rot);
            int ix0 = Mathf.Max(0, Mathf.FloorToInt((centro.x - r - s_x0) * s_inv)), ix1 = Mathf.Min(s_nx - 1, Mathf.CeilToInt((centro.x + r - s_x0) * s_inv));
            int iz0 = Mathf.Max(0, Mathf.FloorToInt((centro.z - r - s_z0) * s_inv)), iz1 = Mathf.Min(s_nz - 1, Mathf.CeilToInt((centro.z + r - s_z0) * s_inv));
            for (int iz = iz0; iz <= iz1; iz++)
                for (int ix = ix0; ix <= ix1; ix++)
                {
                    int i = iz * s_nx + ix;
                    if (s_h[i] <= 0f) continue;   // i nodi in mare restano: servono alla riva
                    var l = inv * new Vector3(s_x0 + ix * s_cella - centro.x, 0f, s_z0 + iz * s_cella - centro.z);
                    if (l.x >= min.x - m && l.x <= max.x + m && l.z >= min.z - m && l.z <= max.z + m) s_h[i] = q;
                }
        }

        /// <summary>Quota del nodo (colonna, riga) della griglia.</summary>
        public static float Nodo(int ix, int iz)
        {
            if (s_h == null) return 0f;
            float q = s_h[Mathf.Clamp(iz, 0, s_nz - 1) * s_nx + Mathf.Clamp(ix, 0, s_nx - 1)];
            return q > 0f ? q : 0f;
        }

        /// <summary>Il punto alzato della quota del terreno: p.y è l'altezza dal suolo.</summary>
        public static Vector3 Su(Vector3 p) { p.y += Quota(p.x, p.z); return p; }

        /// <summary>Il punto appoggiato al terreno (p.y viene ignorata).</summary>
        public static Vector3 A(Vector3 p) { p.y = Quota(p.x, p.z); return p; }

        /// <summary>Normale del terreno (addolcita su mezza cella per lato).</summary>
        public static Vector3 Normale(float x, float z)
        {
            if (s_h == null) return Vector3.up;
            float d = s_cella * 0.5f;
            float dx = (Quota(x + d, z) - Quota(x - d, z)) / (2f * d), dz = (Quota(x, z + d) - Quota(x, z - d)) / (2f * d);
            return new Vector3(-dx, 1f, -dz).normalized;
        }

        // ------------------------------------------------------------------ posa della geometria sul terreno

        // punti più vicini di così a una linea della griglia (in celle: 7 mm) valgono "sulla linea":
        // a 15 km dall'origine i float hanno una precisione di circa 1 mm
        const float Eps = 0.0003f;

        static readonly List<int> s_tri = new List<int>();
        static readonly List<List<int>> s_ora = new List<List<int>>(), s_poi = new List<List<int>>();
        static readonly Stack<List<int>> s_liberi = new Stack<List<int>>();
        static readonly List<float> s_s = new List<float>();
        static long[] s_faccia = new long[0];
        static float[] s_ancora = new float[0];
        /// <summary>Sotto questa altezza (in piano) un vertice di un palazzo rigido è "a terra" e segue il terreno.</summary>
        const float PiedeRigido = 0.02f;

        /// <summary>Quota a cui posare un palazzo intero: la più alta del terreno lungo la sua pianta (non resta mai interrato;
        /// a valle il muro scende fino a terra).</summary>
        // ponytail: una quota sola per pianta; un isolato lungo in forte pendenza andrebbe spezzato a gradoni
        public static float QuotaCasa(List<Vector3> pianta)
        {
            float q = float.MinValue;
            foreach (var p in pianta) q = Mathf.Max(q, Quota(p.x, p.z));
            return q;
        }

        static List<int> Lista() { if (s_liberi.Count > 0) { var l = s_liberi.Pop(); l.Clear(); return l; } return new List<int>(8); }

        /// <summary>
        /// Posa sul terreno la geometria costruita in piano: taglia i triangoli lungo le linee della griglia del
        /// rilievo (così ogni pezzo sta su una faccia sola del terreno) e alza ogni vertice della quota sotto di lui.
        /// I muri restano verticali; tetti e pavimenti seguono la pendenza.
        /// </summary>
        /// <param name="normaliDelTerreno">le normali diventano quelle del terreno (per il suolo: luce giusta sulle pendenze)</param>
        /// <param name="scarta">se c'è, i pezzi che cadono nelle celle (colonna, riga) per cui ritorna true vengono tolti</param>
        public static void Posa(MeshBuilder mb, bool normaliDelTerreno = false, System.Func<int, int, bool> scarta = null)
        {
            if (s_h == null || mb.vertices.Count == 0) return;
            var v = mb.vertices; var t = mb.triangles;
            // palazzi rigidi (MeshBatcher.Ancora): niente tagli, e sotto una quota sola per tutto il palazzo
            int rigidi = 0;
            if (mb.ancore.Count > 0)
            {
                rigidi = v.Count;
                if (s_ancora.Length < rigidi) s_ancora = new float[Mathf.NextPowerOfTwo(rigidi)];
                for (int i = 0; i < rigidi; i++) s_ancora[i] = float.NaN;
                foreach (var r in mb.ancore)
                    for (int i = r.da; i < r.a; i++) s_ancora[i] = r.quota;
            }
            // faccia del terreno sotto ogni vertice (cella e lato della diagonale): quasi tutti i triangoli stanno
            // dentro una faccia sola e passano senza tagli
            int n = v.Count;
            if (s_faccia.Length < n) s_faccia = new long[Mathf.NextPowerOfTwo(n)];
            for (int i = 0; i < n; i++)
            {
                float gx = (v[i].x - s_x0) * s_inv, gz = (v[i].z - s_z0) * s_inv;
                int ix = Mathf.FloorToInt(gx), iz = Mathf.FloorToInt(gz);
                s_faccia[i] = ((long)ix << 33) ^ ((long)(uint)iz << 1) ^ (gx - ix >= gz - iz ? 1L : 0L);
            }
            s_tri.Clear();
            for (int i = 0; i < t.Count; i += 3)
            {
                int a = t[i], b = t[i + 1], c = t[i + 2];
                if (a < rigidi && !float.IsNaN(s_ancora[a])) { s_tri.Add(a); s_tri.Add(b); s_tri.Add(c); continue; }
                if (scarta == null && ((s_faccia[a] == s_faccia[b] && s_faccia[a] == s_faccia[c]) || SenzaTagli(v[a], v[b], v[c])))
                {
                    s_tri.Add(a); s_tri.Add(b); s_tri.Add(c);
                    continue;
                }
                Taglia(mb, a, b, c, scarta);
            }
            t.Clear();
            t.AddRange(s_tri);
            s_tri.Clear();
            for (int i = 0; i < v.Count; i++)
            {
                Vector3 p = v[i];
                // rigido: sopra terra sta alla quota del palazzo; a terra segue il terreno (il muro arriva sempre al suolo)
                if (i < rigidi && !float.IsNaN(s_ancora[i]) && p.y > PiedeRigido) p.y += s_ancora[i];
                else p.y += Quota(p.x, p.z);
                v[i] = p;
                if (normaliDelTerreno) mb.normals[i] = Normale(p.x, p.z);
            }
        }

        // Solo il suolo (strade, piazze, marciapiedi, strisce: strati a pochi millimetri l'uno dall'altro) va tagliato
        // sempre: muri, tetti e oggetti si tagliano solo dove il terreno sotto fa una piega più alta di Tolleranza
        // (tagliarli tutti raddoppiava i triangoli delle case).
        const float AltezzaSuolo = 1f, Tolleranza = 0.03f;

        /// <summary>Il triangolo (in piano) può restare intero? Sì se non è suolo e il terreno sotto è quasi piano.</summary>
        static bool SenzaTagli(Vector3 a, Vector3 b, Vector3 c)
        {
            Vector3 n = Vector3.Cross(b - a, c - a);
            bool verticale = n.y * n.y < 0.09f * n.sqrMagnitude;
            if (!verticale && a.y <= AltezzaSuolo && b.y <= AltezzaSuolo && c.y <= AltezzaSuolo) return false;
            float qa = Quota(a.x, a.z), qb = Quota(b.x, b.z), qc = Quota(c.x, c.z);
            if (!LatoPiano(a, b, qa, qb) || !LatoPiano(b, c, qb, qc) || !LatoPiano(c, a, qc, qa)) return false;
            if (verticale) return true;
            return Mathf.Abs(Quota((a.x + b.x + c.x) / 3f, (a.z + b.z + c.z) / 3f) - (qa + qb + qc) / 3f) <= Tolleranza;
        }

        /// <summary>Lungo il lato il terreno resta entro Tolleranza dalla retta fra i due estremi (a metà; anche ai quarti
        /// se il lato è più lungo di una cella)?</summary>
        static bool LatoPiano(Vector3 a, Vector3 b, float qa, float qb)
        {
            float dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz;
            if (l2 < 0.01f) return true;
            if (Mathf.Abs(Quota(a.x + dx * 0.5f, a.z + dz * 0.5f) - (qa + qb) * 0.5f) > Tolleranza) return false;
            if (l2 <= s_cella * s_cella) return true;
            return Mathf.Abs(Quota(a.x + dx * 0.25f, a.z + dz * 0.25f) - (qa * 0.75f + qb * 0.25f)) <= Tolleranza
                && Mathf.Abs(Quota(a.x + dx * 0.75f, a.z + dz * 0.75f) - (qa * 0.25f + qb * 0.75f)) <= Tolleranza;
        }

        /// <summary>Coordinata del punto rispetto a una famiglia di linee: 0 = colonne, 1 = righe, 2 = diagonali.</summary>
        static float Coord(Vector3 p, int famiglia)
        {
            float gx = (p.x - s_x0) * s_inv, gz = (p.z - s_z0) * s_inv;
            return famiglia == 0 ? gx : famiglia == 1 ? gz : gx - gz;
        }

        static void Taglia(MeshBuilder mb, int a, int b, int c, System.Func<int, int, bool> scarta)
        {
            var v = mb.vertices;
            var primo = Lista();
            primo.Add(a); primo.Add(b); primo.Add(c);
            s_ora.Add(primo);
            for (int famiglia = 0; famiglia < 3; famiglia++)
            {
                foreach (var poly in s_ora)
                {
                    var resto = poly;
                    float min = float.MaxValue, max = float.MinValue;
                    foreach (int i in poly) { float s = Coord(v[i], famiglia); if (s < min) min = s; if (s > max) max = s; }
                    int k0 = Mathf.CeilToInt(min + Eps), k1 = Mathf.FloorToInt(max - Eps);
                    for (int k = k0; k <= k1 && resto != null; k++)
                    {
                        Dividi(mb, resto, famiglia, k, out var sotto, out var sopra);
                        s_liberi.Push(resto);
                        if (sotto != null) s_poi.Add(sotto);
                        resto = sopra;
                    }
                    if (resto != null) s_poi.Add(resto);
                }
                s_ora.Clear();
                s_ora.AddRange(s_poi);
                s_poi.Clear();
            }
            foreach (var poly in s_ora)
            {
                bool tieni = true;
                if (scarta != null)
                {
                    Vector3 g = Vector3.zero;
                    foreach (int i in poly) g += v[i];
                    g /= poly.Count;
                    tieni = !scarta(Mathf.FloorToInt((g.x - s_x0) * s_inv), Mathf.FloorToInt((g.z - s_z0) * s_inv));
                }
                if (tieni)
                    for (int i = 1; i < poly.Count - 1; i++) { s_tri.Add(poly[0]); s_tri.Add(poly[i]); s_tri.Add(poly[i + 1]); }
                s_liberi.Push(poly);
            }
            s_ora.Clear();
        }

        /// <summary>Divide un poligono convesso lungo la linea k di una famiglia: la parte sotto e quella sopra
        /// (null se vuote). I vertici nuovi sui lati tagliati vengono aggiunti alla mesh.</summary>
        static void Dividi(MeshBuilder mb, List<int> poly, int famiglia, int k, out List<int> sotto, out List<int> sopra)
        {
            var v = mb.vertices;
            s_s.Clear();
            foreach (int i in poly) s_s.Add(Coord(v[i], famiglia) - k);
            sotto = Lista(); sopra = Lista();
            int n = poly.Count;
            for (int i = 0; i < n; i++)
            {
                int j = (i + 1) % n;
                float si = s_s[i], sj = s_s[j];
                if (si <= Eps) sotto.Add(poly[i]);
                if (si >= -Eps) sopra.Add(poly[i]);
                if ((si < -Eps && sj > Eps) || (si > Eps && sj < -Eps))
                {
                    // sempre dal punto più basso al più alto: due triangoli vicini tagliano il lato comune nello stesso punto
                    int lo = si < sj ? poly[i] : poly[j], hi = si < sj ? poly[j] : poly[i];
                    float slo = si < sj ? si : sj, shi = si < sj ? sj : si;
                    float u = -slo / (shi - slo);
                    int m = v.Count;
                    v.Add(Vector3.LerpUnclamped(v[lo], v[hi], u));
                    mb.normals.Add(Vector3.LerpUnclamped(mb.normals[lo], mb.normals[hi], u));
                    mb.uvs.Add(Vector2.LerpUnclamped(mb.uvs[lo], mb.uvs[hi], u));
                    sotto.Add(m); sopra.Add(m);
                }
            }
            if (sotto.Count < 3 || TuttiSullaLinea(sotto, poly)) { s_liberi.Push(sotto); sotto = null; }
            if (sopra.Count < 3 || TuttiSullaLinea(sopra, poly)) { s_liberi.Push(sopra); sopra = null; }
        }

        /// <summary>Il pezzo è solo un lato del poligono appoggiato alla linea (nessun punto fuori)?</summary>
        static bool TuttiSullaLinea(List<int> pezzo, List<int> poly)
        {
            for (int i = 0; i < poly.Count; i++)
            {
                if (Mathf.Abs(s_s[i]) <= Eps) continue;
                if (pezzo.Contains(poly[i])) return false;
            }
            return true;
        }
    }
}
