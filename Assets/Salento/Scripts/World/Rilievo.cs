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
    ///
    /// Dove una città è chiusa da mura a picco il terreno ha più strati (<see cref="Terrapieno"/>): a Gallipoli vecchia uno
    /// solo, il pianoro; a Otranto anche il fossato, il castello, le torri e i ponti. Dentro il giro di uno strato vale la sua
    /// quota, fuori quella del terreno normale; dove si sovrappongono vince il primo. Chi posa la geometria la taglia anche
    /// lungo i giri; i muri fra le due quote li costruisce <see cref="Mura"/>.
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
            LeggiTerrapieni(b, 24 + nx * nz * 2, ref max);
            Massima = max;
        }

        // ------------------------------------------------------------------ strati chiusi da mura

        /// <summary>Uno strato di terreno chiuso da mura: il giro (coordinate di gioco) e le quote dentro, sulla stessa
        /// griglia del rilievo.</summary>
        public sealed class Terrapieno
        {
            public const byte Muro = 0, Porta = 1, Varco = 2, Arcata = 3, Archi = 4, Scala = 5;
            /// <summary>Che cos'è lo strato. Passerella = ponte senza parapetto (ce l'ha già il modello che ci sta sopra).
            /// Strada = via rialzata su muri di sostegno, col parapetto a pilastrini (il ponte del Seicento a Gallipoli).
            /// Cava = scavo con le pareti tagliate dritte nella pietra (Melpignano).
            /// Canale = scavo col fondo sotto il livello del mare, l'unico che scende sotto zero (Torre San Giovanni).
            /// Viadotto = strada alta sopra una valle, su travi e piloni di cemento (la tangenziale di Otranto): Viadotti.Impalcato.
            /// Lungomare = la parte di una marina sopra il muro della riva (Santa Maria al Bagno): il suolo è quello del paese.</summary>
            public const byte Pianoro = 0, Fossato = 1, Ponte = 2, Basamento = 3, Torre = 4, Passerella = 5, Strada = 6, Lungomare = 7, Cava = 8, Canale = 9, Viadotto = 10;
            public byte genere;
            public bool ponte => genere == Ponte || genere == Passerella || genere == Viadotto;
            /// <summary>Più basso del terreno attorno: il muro guarda dentro.</summary>
            public bool scavo => genere == Fossato || genere == Cava || genere == Canale;
            public Vector2[] giro;
            /// <summary>Tipo del lato da giro[i] a giro[i+1]: muro, porta (niente muro: le due quote coincidono, o il muro è di un
            /// altro strato), varco (muro senza parapetto), arcata (fianco di un ponte), archi (muro sull'acqua con le arcate),
            /// scala (apertura da cui scende una scaletta).</summary>
            public byte[] lati;
            /// <summary>Lo strato che sta di là dal lato (0 = terreno normale, k = Terrapieni[k-1]).</summary>
            public byte[] altro;
            public Rect riquadro;
            internal int ix, iz, nx, nz;
            internal float[] h;
            byte[] m_raster;     // quadretti da 1 m: 0 fuori, 1 dentro, 2 vicino al giro
            int m_rw, m_rh;

            internal void Prepara()
            {
                Vector2 a = giro[0], b = giro[0];
                foreach (var p in giro) { a = Vector2.Min(a, p); b = Vector2.Max(b, p); }
                riquadro = Rect.MinMaxRect(a.x - 2f, a.y - 2f, b.x + 2f, b.y + 2f);
                m_rw = Mathf.CeilToInt(riquadro.width); m_rh = Mathf.CeilToInt(riquadro.height);
                m_raster = new byte[m_rw * m_rh];
                // riga per riga: dove la riga incrocia il giro si passa da fuori a dentro
                var tagli = new List<float>();
                for (int r = 0; r < m_rh; r++)
                {
                    float z = riquadro.yMin + r + 0.5f;
                    tagli.Clear();
                    for (int i = 0, j = giro.Length - 1; i < giro.Length; j = i++)
                    {
                        Vector2 p = giro[i], q = giro[j];
                        if ((p.y > z) != (q.y > z)) tagli.Add((q.x - p.x) * (z - p.y) / (q.y - p.y) + p.x);
                    }
                    tagli.Sort();
                    for (int k = 0; k + 1 < tagli.Count; k += 2)
                        for (int c = Mathf.Max(0, Mathf.CeilToInt(tagli[k] - riquadro.xMin - 0.5f)); c < m_rw && riquadro.xMin + c + 0.5f < tagli[k + 1]; c++)
                            m_raster[r * m_rw + c] = 1;
                }
                for (int i = 0; i < giro.Length; i++)
                {
                    Vector2 p = giro[i], q = giro[(i + 1) % giro.Length];
                    int n = Mathf.CeilToInt((q - p).magnitude * 2f) + 1;
                    for (int k = 0; k <= n; k++)
                    {
                        Vector2 v = Vector2.Lerp(p, q, k / (float)n);
                        int c = (int)(v.x - riquadro.xMin), r = (int)(v.y - riquadro.yMin);
                        for (int dr = -1; dr <= 1; dr++)
                            for (int dc = -1; dc <= 1; dc++)
                                if (r + dr >= 0 && c + dc >= 0 && r + dr < m_rh && c + dc < m_rw) m_raster[(r + dr) * m_rw + c + dc] = 2;
                    }
                }
            }

            bool Esatto(float x, float z)
            {
                bool s = false;
                for (int i = 0, j = giro.Length - 1; i < giro.Length; j = i++)
                {
                    Vector2 a = giro[i], b = giro[j];
                    if ((a.y > z) != (b.y > z) && x < (b.x - a.x) * (z - a.y) / (b.y - a.y) + a.x) s = !s;
                }
                return s;
            }

            public bool Dentro(float x, float z)
            {
                if (x < riquadro.xMin || z < riquadro.yMin || x >= riquadro.xMax || z >= riquadro.yMax) return false;
                int c = (int)(x - riquadro.xMin), r = (int)(z - riquadro.yMin);
                if (c >= m_rw || r >= m_rh) return false;
                byte v = m_raster[r * m_rw + c];
                return v == 2 ? Esatto(x, z) : v == 1;
            }

            /// <summary>Il rettangolo può toccare il giro?</summary>
            internal bool SulGiro(float x0, float z0, float x1, float z1)
            {
                if (x1 < riquadro.xMin || z1 < riquadro.yMin || x0 >= riquadro.xMax || z0 >= riquadro.yMax) return false;
                if ((x1 - x0) * (z1 - z0) > 2500f) return true;
                int c0 = Mathf.Max(0, (int)(x0 - riquadro.xMin)), c1 = Mathf.Min(m_rw - 1, (int)(x1 - riquadro.xMin));
                int r0 = Mathf.Max(0, (int)(z0 - riquadro.yMin)), r1 = Mathf.Min(m_rh - 1, (int)(z1 - riquadro.yMin));
                for (int r = r0; r <= r1; r++)
                    for (int c = c0; c <= c1; c++)
                        if (m_raster[r * m_rw + c] == 2) return true;
                return false;
            }

            /// <summary>Quota dello strato (prolungata oltre il giro).</summary>
            public float Quota(float x, float z) => Interpola(h, nx, nz, (x - s_x0) * s_inv - ix, (z - s_z0) * s_inv - iz, genere == Canale ? -10f : 0f);
        }

        static Terrapieno[] s_terrapieni = new Terrapieno[0];
        public static IReadOnlyList<Terrapieno> Terrapieni => s_terrapieni;

        /// <summary>In coda alle quote: "TRP2", quanti, e per ognuno genere, giro, tipo dei lati, strati vicini e quote
        /// (Tools/terrapieni.py).</summary>
        static void LeggiTerrapieni(byte[] b, int o, ref float max)
        {
            s_terrapieni = new Terrapieno[0];
            if (b.Length < o + 8 || b[o] != 'T' || b[o + 1] != 'R' || b[o + 2] != 'P' || b[o + 3] != '2') return;
            var tutti = new Terrapieno[System.BitConverter.ToInt32(b, o + 4)];
            o += 8;
            for (int k = 0; k < tutti.Length; k++)
            {
                int n = System.BitConverter.ToInt32(b, o + 4);
                var t = new Terrapieno
                {
                    genere = b[o],
                    ix = System.BitConverter.ToInt32(b, o + 8), iz = System.BitConverter.ToInt32(b, o + 12),
                    nx = System.BitConverter.ToInt32(b, o + 16), nz = System.BitConverter.ToInt32(b, o + 20),
                    giro = new Vector2[n], lati = new byte[n], altro = new byte[n],
                };
                o += 24;
                for (int i = 0; i < n; i++, o += 8) t.giro[i] = new Vector2(System.BitConverter.ToSingle(b, o), System.BitConverter.ToSingle(b, o + 4));
                for (int i = 0; i < n; i++, o++) t.lati[i] = b[o];
                for (int i = 0; i < n; i++, o++) t.altro[i] = b[o];
                t.h = new float[t.nx * t.nz];
                for (int i = 0; i < t.h.Length; i++, o += 2) { t.h[i] = (short)(b[o] | (b[o + 1] << 8)) * 0.01f; if (t.h[i] > max) max = t.h[i]; }
                t.Prepara();
                tutti[k] = t;
            }
            s_terrapieni = tutti;
        }

        /// <summary>Lo strato di terreno in quel punto: 0 = terreno normale, k = dentro il giro di Terrapieni[k-1].</summary>
        public static int Strato(float x, float z)
        {
            for (int k = 0; k < s_terrapieni.Length; k++) if (s_terrapieni[k].Dentro(x, z)) return k + 1;
            return 0;
        }

        /// <summary>Il punto è sul piano di un viadotto (o sotto)?</summary>
        public static bool SulViadotto(float x, float z)
        {
            int k = Strato(x, z);
            return k > 0 && s_terrapieni[k - 1].genere == Terrapieno.Viadotto;
        }

        /// <summary>Quota di uno strato, anche dove non è il primo (il fossato sotto un ponte, il piede di un muro).</summary>
        public static float QuotaStrato(float x, float z, int strato) => strato == 0 ? QuotaBassa(x, z) : s_terrapieni[strato - 1].Quota(x, z);

        /// <summary>Attorno al punto il terreno è tutto alla quota di quello strato? Se no in mezzo c'è il filo di un muro, e un oggetto
        /// messo lì resterebbe metà sopra e metà sotto.</summary>
        public static bool StessoPiano(float x, float z, int strato, float raggio)
        {
            for (int k = 0; k < 5; k++)
            {
                float u = x + (k == 1 ? raggio : k == 2 ? -raggio : 0f), v = z + (k == 3 ? raggio : k == 4 ? -raggio : 0f);
                if (Strato(u, v) != strato && Mathf.Abs(Quota(u, v) - QuotaStrato(u, v, strato)) > 0.25f) return false;
            }
            return true;
        }

        static float Interpola(float[] h, int nx, int nz, float gx, float gz, float minimo = 0f)
        {
            int ix = (int)gx, iz = (int)gz;
            if (gx < 0f) ix = 0; else if (ix > nx - 2) ix = nx - 2;
            if (gz < 0f) iz = 0; else if (iz > nz - 2) iz = nz - 2;
            float fx = gx - ix, fz = gz - iz;
            if (fx < 0f) fx = 0f; else if (fx > 1f) fx = 1f;
            if (fz < 0f) fz = 0f; else if (fz > 1f) fz = 1f;
            int i = iz * nx + ix;
            float h00 = h[i], h11 = h[i + nx + 1], q;
            if (fx >= fz) { float h10 = h[i + 1]; q = h00 + (h10 - h00) * fx + (h11 - h10) * fz; }
            else { float h01 = h[i + nx]; q = h00 + (h11 - h01) * fx + (h01 - h00) * fz; }
            return q > minimo ? q : minimo;
        }

        /// <summary>Quota del terreno (m) nel punto (x, z) della mappa. Mai sotto zero.</summary>
        public static float Quota(float x, float z)
        {
            if (s_h == null) return 0f;
            for (int k = 0; k < s_terrapieni.Length; k++) if (s_terrapieni[k].Dentro(x, z)) return s_terrapieni[k].Quota(x, z);
            return QuotaBassa(x, z);
        }

        /// <summary>Quota del terreno senza contare gli strati chiusi da mura: il piede del muro, la riva.</summary>
        public static float QuotaBassa(float x, float z) => s_h == null ? 0f : Interpola(s_h, s_nx, s_nz, (x - s_x0) * s_inv, (z - s_z0) * s_inv);

        public static float Quota(Vector3 p) => Quota(p.x, p.z);

        /// <summary>Spiana il terreno sotto un rettangolo girato (la pianta di un monumento: min e max nel suo sistema,
        /// attorno a centro): i nodi di terra della griglia che toccano la pianta prendono la quota del centro, e la
        /// pendenza riprende nella cella dopo. Va chiamato prima di costruire terra, strade e paesi.
        /// Senza, un modello col pavimento in piano restava per aria da un lato e interrato dall'altro.</summary>
        public static void Spiana(Vector3 centro, Quaternion rot, Vector3 min, Vector3 max)
        {
            if (s_h == null) return;
            int strato = Strato(centro.x, centro.z);
            var h = strato == 0 ? s_h : s_terrapieni[strato - 1].h;
            int gx = 0, gz = 0, gnx = s_nx, gnz = s_nz;
            if (strato > 0) { var t = s_terrapieni[strato - 1]; gx = t.ix; gz = t.iz; gnx = t.nx; gnz = t.nz; }
            float q = Quota(centro.x, centro.z), m = s_cella * 1.45f;   // 1,45 celle: copre ogni cella che tocca la pianta
            float r = new Vector2(Mathf.Max(-min.x, max.x), Mathf.Max(-min.z, max.z)).magnitude + m;
            var inv = Quaternion.Inverse(rot);
            int ix0 = Mathf.Max(gx, Mathf.FloorToInt((centro.x - r - s_x0) * s_inv)), ix1 = Mathf.Min(gx + gnx - 1, Mathf.CeilToInt((centro.x + r - s_x0) * s_inv));
            int iz0 = Mathf.Max(gz, Mathf.FloorToInt((centro.z - r - s_z0) * s_inv)), iz1 = Mathf.Min(gz + gnz - 1, Mathf.CeilToInt((centro.z + r - s_z0) * s_inv));
            for (int iz = iz0; iz <= iz1; iz++)
                for (int ix = ix0; ix <= ix1; ix++)
                {
                    int i = (iz - gz) * gnx + ix - gx;
                    if (h[i] <= 0f) continue;   // i nodi in mare restano: servono alla riva
                    var l = inv * new Vector3(s_x0 + ix * s_cella - centro.x, 0f, s_z0 + iz * s_cella - centro.z);
                    if (l.x >= min.x - m && l.x <= max.x + m && l.z >= min.z - m && l.z <= max.z + m) h[i] = q;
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
            return s_h == null ? Vector3.up : Normale(x, z, Strato(x, z));
        }

        static Vector3 Normale(float x, float z, int strato)
        {
            float d = s_cella * 0.5f;
            float dx = (QuotaStrato(x + d, z, strato) - QuotaStrato(x - d, z, strato)) / (2f * d);
            float dz = (QuotaStrato(x, z + d, strato) - QuotaStrato(x, z - d, strato)) / (2f * d);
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
        // strato di ogni vertice vicino a un giro di mura (-1 = si decide dalla posizione): lungo il muro lo stesso punto
        // ha due quote, e ogni pezzo tiene la sua
        static readonly List<int> s_strato = new List<int>();
        /// <summary>Sotto questa altezza (in piano) un vertice di un palazzo rigido è "a terra" e segue il terreno.</summary>
        const float PiedeRigido = 0.02f;

        /// <summary>Quota a cui posare un palazzo intero: la più alta del terreno lungo la sua pianta (non resta mai interrato;
        /// a valle il muro scende fino a terra).</summary>
        // una quota sola per pianta: un isolato lungo in salita viene prima diviso in case (OsmTownBuilder.Gradoni)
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
            s_strato.Clear();
            bool pianori = false;
            if (s_terrapieni.Length > 0)
            {
                Vector2 lo = new Vector2(float.MaxValue, float.MaxValue), hi = -lo;
                for (int i = 0; i < n; i++) { var q = new Vector2(v[i].x, v[i].z); lo = Vector2.Min(lo, q); hi = Vector2.Max(hi, q); }
                foreach (var tp in s_terrapieni) pianori |= tp.riquadro.Overlaps(Rect.MinMaxRect(lo.x, lo.y, hi.x, hi.y));
            }
            for (int i = 0; i < t.Count; i += 3)
            {
                int a = t[i], b = t[i + 1], c = t[i + 2];
                if (a < rigidi && !float.IsNaN(s_ancora[a])) { s_tri.Add(a); s_tri.Add(b); s_tri.Add(c); continue; }
                if (pianori && SulGiro(v[a], v[b], v[c])) { Taglia(mb, a, b, c, scarta, true); continue; }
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
                // rigido: sopra terra (o sotto: i piani a valle) sta alla quota del palazzo; a terra, y = 0, segue il terreno
                if (i < rigidi && !float.IsNaN(s_ancora[i]) && Mathf.Abs(p.y) > PiedeRigido) p.y += s_ancora[i];
                else
                {
                    int strato = i < s_strato.Count && s_strato[i] >= 0 ? s_strato[i] : pianori ? Strato(p.x, p.z) : 0;
                    p.y += i < s_strato.Count && s_strato[i] >= 0 ? QuotaCucita(p.x, p.z, strato) : QuotaStrato(p.x, p.z, strato);
                    if (normaliDelTerreno) mb.normals[i] = Normale(p.x, p.z, strato);
                }
                v[i] = p;
            }
        }

        /// <summary>Quota di uno strato in un punto; sul confine con un altro strato alto quasi uguale (le quote sono salvate a
        /// centimetri interi), la media dei due: se no fra l'uno e l'altro resta aperto un filo.</summary>
        static float QuotaCucita(float x, float z, int strato)
        {
            float q = QuotaStrato(x, z, strato), somma = q;
            int n = 1, visto = -1, prima = -1;
            for (int k = 0; k < 4; k++)
            {
                int altro = Strato(x + (k == 0 ? Passo : k == 1 ? -Passo : 0f), z + (k == 2 ? Passo : k == 3 ? -Passo : 0f));
                if (altro == strato || altro == visto || altro == prima) continue;
                prima = visto; visto = altro;
                float r = QuotaStrato(x, z, altro);
                if (Mathf.Abs(r - q) < Cucitura) { somma += r; n++; }
            }
            return somma / n;
        }

        const float Passo = 0.02f, Cucitura = 0.04f;

        /// <summary>Il triangolo può toccare un giro di mura?</summary>
        static bool SulGiro(Vector3 a, Vector3 b, Vector3 c)
        {
            float x0 = Mathf.Min(a.x, Mathf.Min(b.x, c.x)), x1 = Mathf.Max(a.x, Mathf.Max(b.x, c.x));
            float z0 = Mathf.Min(a.z, Mathf.Min(b.z, c.z)), z1 = Mathf.Max(a.z, Mathf.Max(b.z, c.z));
            foreach (var t in s_terrapieni) if (t.SulGiro(x0, z0, x1, z1)) return true;
            return false;
        }

        /// <summary>Taglia i pezzi (poligoni convessi in s_ora) lungo i giri che toccano e segna di quale strato è ognuno.</summary>
        static void TagliaGiri(MeshBuilder mb)
        {
            var v = mb.vertices;
            Vector2 lo = new Vector2(float.MaxValue, float.MaxValue), hi = -lo;
            foreach (var poly in s_ora) foreach (int i in poly) { var q = new Vector2(v[i].x, v[i].z); lo = Vector2.Min(lo, q); hi = Vector2.Max(hi, q); }
            foreach (var t in s_terrapieni) if (t.SulGiro(lo.x, lo.y, hi.x, hi.y)) TagliaGiro(mb, t.giro, lo, hi);
            while (s_strato.Count < v.Count) s_strato.Add(-1);
            foreach (var poly in s_ora)
            {
                Vector3 g = Vector3.zero;
                foreach (int i in poly) g += v[i];
                g /= poly.Count;
                int strato = Strato(g.x, g.z);
                for (int k = 0; k < poly.Count; k++)
                {
                    int i = poly[k];
                    if (s_strato[i] == strato) continue;
                    if (s_strato[i] >= 0)
                    {
                        v.Add(v[i]); mb.normals.Add(mb.normals[i]); mb.uvs.Add(mb.uvs[i]); s_strato.Add(-1);
                        poly[k] = i = v.Count - 1;
                    }
                    s_strato[i] = strato;
                }
            }
        }

        static void TagliaGiro(MeshBuilder mb, Vector2[] giro, Vector2 lo, Vector2 hi)
        {
            var v = mb.vertices;
            for (int e = 0; e < giro.Length; e++)
            {
                Vector2 a = giro[e], b = giro[(e + 1) % giro.Length];
                if (Mathf.Max(a.x, b.x) < lo.x || Mathf.Min(a.x, b.x) > hi.x || Mathf.Max(a.y, b.y) < lo.y || Mathf.Min(a.y, b.y) > hi.y) continue;
                float lungo = (b - a).magnitude;
                Vector2 d = (b - a) / lungo;
                foreach (var poly in s_ora)
                {
                    // distanza dalla retta del lato e punto lungo il lato: si taglia solo se la retta entra nel pezzo dentro il lato
                    s_s.Clear();
                    float u0 = float.MaxValue, u1 = float.MinValue, sMin = 0f, sMax = 0f;
                    foreach (int i in poly)
                    {
                        float s = (v[i].x - a.x) * d.y - (v[i].z - a.y) * d.x;
                        s_s.Add(s);
                        sMin = Mathf.Min(sMin, s); sMax = Mathf.Max(sMax, s);
                    }
                    if (sMin > -EpsGiro || sMax < EpsGiro) { s_poi.Add(poly); continue; }
                    for (int i = 0; i < poly.Count; i++)
                    {
                        int j = (i + 1) % poly.Count;
                        if ((s_s[i] >= 0f) == (s_s[j] >= 0f)) continue;
                        Vector3 p = Vector3.LerpUnclamped(v[poly[i]], v[poly[j]], s_s[i] / (s_s[i] - s_s[j]));
                        float u = (p.x - a.x) * d.x + (p.z - a.y) * d.y;
                        u0 = Mathf.Min(u0, u); u1 = Mathf.Max(u1, u);
                    }
                    if (u1 < 0.001f || u0 > lungo - 0.001f) { s_poi.Add(poly); continue; }
                    Dividi(mb, poly, EpsGiro, out var sotto, out var sopra);
                    s_liberi.Push(poly);
                    if (sotto != null) s_poi.Add(sotto);
                    if (sopra != null) s_poi.Add(sopra);
                }
                s_ora.Clear();
                s_ora.AddRange(s_poi);
                s_poi.Clear();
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

        static void Taglia(MeshBuilder mb, int a, int b, int c, System.Func<int, int, bool> scarta, bool giri = false)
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
            if (giri) TagliaGiri(mb);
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
            s_s.Clear();
            foreach (int i in poly) s_s.Add(Coord(mb.vertices[i], famiglia) - k);
            Dividi(mb, poly, Eps, out sotto, out sopra);
        }

        const float EpsGiro = 0.005f;

        /// <summary>Divide un poligono convesso dove il valore già messo in s_s (uno per vertice) passa per zero.</summary>
        static void Dividi(MeshBuilder mb, List<int> poly, float eps, out List<int> sotto, out List<int> sopra)
        {
            var v = mb.vertices;
            sotto = Lista(); sopra = Lista();
            int n = poly.Count;
            for (int i = 0; i < n; i++)
            {
                int j = (i + 1) % n;
                float si = s_s[i], sj = s_s[j];
                if (si <= eps) sotto.Add(poly[i]);
                if (si >= -eps) sopra.Add(poly[i]);
                if ((si < -eps && sj > eps) || (si > eps && sj < -eps))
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
            if (sotto.Count < 3 || TuttiSullaLinea(sotto, poly, eps)) { s_liberi.Push(sotto); sotto = null; }
            if (sopra.Count < 3 || TuttiSullaLinea(sopra, poly, eps)) { s_liberi.Push(sopra); sopra = null; }
        }

        /// <summary>Il pezzo è solo un lato del poligono appoggiato alla linea (nessun punto fuori)?</summary>
        static bool TuttiSullaLinea(List<int> pezzo, List<int> poly, float eps)
        {
            for (int i = 0; i < poly.Count; i++)
            {
                if (Mathf.Abs(s_s[i]) <= eps) continue;
                if (pezzo.Contains(poly[i])) return false;
            }
            return true;
        }
    }
}
