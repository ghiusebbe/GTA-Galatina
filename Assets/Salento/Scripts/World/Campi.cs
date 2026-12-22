using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// I campi della campagna, senza griglia. Il territorio è diviso in contrade irregolari (celle di Voronoi larghe
    /// circa 480 m); ogni contrada ha il suo orientamento, di solito quello della strada più vicina, ed è tagliata in
    /// strisce di altezza diversa, ogni striscia in campi di lunghezza diversa. Misure come quelle vere del DBT Puglia
    /// attorno a Galatina (lato corto 22-125 m, lato lungo 55-245 m, in media 0,8 ettari).
    /// Lo stesso conto lo fa lo shader Salento/Terreno (funzione campi) leggendo la texture creata qui: confini dipinti,
    /// alberi e muretti (MurettiCampi) combaciano. Se cambi una formula, cambiala in tutti e due.
    /// </summary>
    public class Campi
    {
        public const float Lato = 480f;    // passo delle contrade
        const int N = 128;                 // la texture: N righe di numeri a caso, poi N righe di contrade
        const float Sparse = 0.7f, Storte = 0.7f;   // quanto si spostano i centri delle contrade e i confini fra i campi

        public struct Campo
        {
            public Vector2 centro, u, v;   // assi: u lungo la striscia, v di traverso
            public float mezzoU, mezzoV;
            public bool seminativo;        // terra lavorata, alberi solo sul bordo; altrimenti uliveto
            public float sorte;            // 0-1, fisso per il campo
            public float tinta;            // 0-1, quella dello shader: i seminativi oltre 0,6 sono verdi
            public int id;                 // per Caso
            public Vector2 Punto(float a, float b) => centro + u * a + v * b;

            /// <summary>I seminativi hanno un filare di alberi su nessuno, uno o due lati: quelli dove a (o b) è più basso.</summary>
            public bool FilareU => seminativo && sorte < 0.35f;
            public bool FilareV => seminativo && sorte > 0.25f && sorte < 0.65f;

            /// <summary>Metri quadri di un campo intero (sul confine della contrada ne resta meno).</summary>
            public float Area => mezzoU * mezzoV * 4f;

            /// <summary>Numero fra 0 e 1 fisso per il campo e per il seme.</summary>
            public float Caso(int seme)
            {
                uint h = (uint)id ^ (uint)(seme * 83492791);
                h ^= h >> 13; h *= 0x5bd1e995; h ^= h >> 15;
                return (h & 0xffffff) / 16777216f;
            }

            /// <summary>Metri dal più vicino dei quattro lati (negativi = fuori); 'filare' si toglie dai lati con gli alberi.</summary>
            public float Interno(Vector2 p, float filare = 0f)
            {
                p -= centro;
                float a = Vector2.Dot(p, u), b = Vector2.Dot(p, v);
                return Mathf.Min(Mathf.Min(mezzoU - a, mezzoU + a - (FilareU ? filare : 0f)), Mathf.Min(mezzoV - b, mezzoV + b - (FilareV ? filare : 0f)));
            }
        }

        readonly Color32[] m_px = new Color32[N * N * 2];
        readonly int m_cx0, m_cz0, m_ncx, m_ncz;

        /// <param name="direzione">direzione della strada vicina al punto, o zero se non ce n'è</param>
        public Campi(Bounds bounds, System.Func<Vector2, Vector2> direzione)
        {
            // l'angolo resta fermo anche se la mappa si restringe: i numeri a caso si contano da qui, e i campi attorno ai luoghi
            // fatti su misura (uliveto di nonna Tetta) devono restare quelli
            m_cx0 = Mathf.Min(-34, Mathf.FloorToInt(bounds.min.x / Lato) - 1); m_cz0 = Mathf.Min(-36, Mathf.FloorToInt(bounds.min.z / Lato) - 1);
            m_ncx = Mathf.Min(N, Mathf.CeilToInt(bounds.max.x / Lato) + 1 - m_cx0);
            m_ncz = Mathf.Min(N, Mathf.CeilToInt(bounds.max.z / Lato) + 1 - m_cz0);
            var rng = new System.Random(160);
            for (int i = 0; i < m_px.Length; i++) m_px[i] = new Color32((byte)rng.Next(256), (byte)rng.Next(256), (byte)rng.Next(256), (byte)rng.Next(256));
            for (int z = 0; z < m_ncz; z++)
            for (int x = 0; x < m_ncx; x++)
            {
                ref Color32 c = ref m_px[(N + z) * N + x];
                Vector2 d = direzione(Centro(m_cx0 + x, m_cz0 + z));
                if (d == Vector2.zero) continue;
                float giro = Mathf.Atan2(d.y, d.x) / Mathf.PI + ((c.a & 1) == 0 ? 0.5f : 0f);   // strisce lungo la strada o di testa
                c.b = (byte)Mathf.RoundToInt(Mathf.Repeat(giro, 1f) * 255f);
            }
        }

        /// <summary>Per lo shader: numeri a caso (righe 0-127) e contrade (righe 128-255), senza filtro né mipmap.</summary>
        public Texture2D Mappa()
        {
            var t = new Texture2D(N, N * 2, TextureFormat.RGBA32, false, true) { name = "mappa_campi", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Point };
            t.SetPixels32(m_px);
            t.Apply(false, true);
            return t;
        }

        public Vector4 Rect => new Vector4(m_cx0, m_cz0, Lato, 1f);
        public Color32[] Pixel => m_px;

        Color32 Contrada(int cx, int cz) => m_px[(N + Mathf.Clamp(cz - m_cz0, 0, N - 1)) * N + Mathf.Clamp(cx - m_cx0, 0, N - 1)];
        Color32 Caso(int a, int b) => m_px[(b & (N - 1)) * N + (a & (N - 1))];

        Vector2 Centro(int cx, int cz)
        {
            Color32 c = Contrada(cx, cz);
            return new Vector2(cx + 0.5f + (c.r / 255f - 0.5f) * Sparse, cz + 0.5f + (c.g / 255f - 0.5f) * Sparse) * Lato;
        }

        // stradella bianca fra due contrade: i muretti stanno ai suoi lati, a questa distanza dal centro
        const float OrloStradella = 3.4f;
        static bool Stradella(int somma) => Mathf.Repeat(somma * 0.618f, 1f) >= 0.5f;

        /// <summary>I confini della contrada: normale verso fuori (x, y), distanza dal centro (z), quanto rientra il muretto (w).</summary>
        List<Vector4> Confini(int cx, int cz, Vector2 c, List<int> somme = null)
        {
            var lati = new List<Vector4>();
            int seme = Contrada(cx, cz).a;
            for (int dz = -2; dz <= 2; dz++)
            for (int dx = -2; dx <= 2; dx++)
            {
                if (dx == 0 && dz == 0) continue;
                Vector2 d = Centro(cx + dx, cz + dz) - c;
                int somma = seme + Contrada(cx + dx, cz + dz).a;
                float l = d.magnitude;
                lati.Add(new Vector4(d.x / l, d.y / l, l * 0.5f, Stradella(somma) ? OrloStradella : 0f));
                somme?.Add(somma);
            }
            return lati;
        }

        /// <summary>Metri dal centro della stradella bianca più vicina (tanti, se attorno alla contrada non ce n'è).</summary>
        public float DallaStradella(Vector2 p)
        {
            var qui = ContradaDi(p);
            var contrada = qui;
            float vicino = float.MaxValue;
            for (int dz = -1; dz <= 1; dz++)
            for (int dx = -1; dx <= 1; dx++)
            {
                float d = (Centro(qui.x + dx, qui.y + dz) - p).sqrMagnitude;
                if (d < vicino) { vicino = d; contrada = new Vector2Int(qui.x + dx, qui.y + dz); }
            }
            Vector2 c = Centro(contrada.x, contrada.y);
            float m = 1000f;
            foreach (var s in Confini(contrada.x, contrada.y, c))
                if (s.w > 0f) m = Mathf.Min(m, Mathf.Abs(s.z - (p.x - c.x) * s.x - (p.y - c.y) * s.y));
            return m;
        }

        /// <summary>
        /// Tutti i campi, contrada per contrada. <paramref name="usa"/> riceve il campo e la funzione che dà la distanza
        /// di un punto dal confine della contrada (negativa = fuori): i campi sul confine sono tagliati di sbieco.
        /// </summary>
        public void Ognuno(System.Action<Campo, System.Func<Vector2, float>> usa)
        {
            for (int cz = m_cz0 + 1; cz < m_cz0 + m_ncz - 1; cz++)
            for (int cx = m_cx0 + 1; cx < m_cx0 + m_ncx - 1; cx++)
                Ognuno(cx, cz, usa);
        }

        /// <summary>I campi di una contrada sola.</summary>
        public void Ognuno(int cx, int cz, System.Action<Campo, System.Func<Vector2, float>> usa)
        {
            if (cx <= m_cx0 || cz <= m_cz0 || cx >= m_cx0 + m_ncx - 1 || cz >= m_cz0 + m_ncz - 1) return;
            Vector2 c = Centro(cx, cz);
            var lati = Confini(cx, cz, c);
            System.Func<Vector2, float> bordo = p =>
            {
                float m = float.MaxValue;
                foreach (var s in lati) m = Mathf.Min(m, s.z - (p.x - c.x) * s.x - (p.y - c.y) * s.y);
                return m;
            };

            Misure(cx, cz, out Color32 k, out Vector2 u, out Vector2 v, out float alto, out float lungo);
            int r1 = Mathf.CeilToInt(Raggio / alto);
            for (int r = -r1; r <= r1; r++)
            {
                Color32 riga = Riga(k, r);
                float v0 = (r + Scarto(riga)) * alto, v1 = (r + 1 + Scarto(Riga(k, r + 1))) * alto;
                float passo = lungo * (0.7f + 0.8f * riga.g / 255f), fase = riga.b / 255f;
                int n1 = Mathf.CeilToInt(Raggio / passo) + 1;
                for (int n = -n1; n <= n1; n++)
                {
                    Color32 q = Caso(n + r * 37, k.a * 3 + r * 11 + 40);
                    float u0 = (n + Scarto(q) - fase) * passo, u1 = (n + 1 + Scarto(Caso(n + 1 + r * 37, k.a * 3 + r * 11 + 40)) - fase) * passo;
                    var campo = new Campo
                    {
                        u = u, v = v, mezzoU = (u1 - u0) * 0.5f, mezzoV = (v1 - v0) * 0.5f,
                        centro = c + u * ((u0 + u1) * 0.5f) + v * ((v0 + v1) * 0.5f),
                        seminativo = q.g > 152, sorte = q.a / 255f, tinta = q.b / 255f,
                        id = cx * 73856093 ^ cz * 19349663 ^ r * 15485863 ^ n * 49979687,
                    };
                    if (bordo(campo.centro) < -Mathf.Sqrt(campo.mezzoU * campo.mezzoU + campo.mezzoV * campo.mezzoV)) continue;
                    usa(campo, bordo);
                }
            }
        }

        /// <summary>I campi di una contrada con la loro sagoma vera, tagliata sul confine della contrada (per la mappa, Carta.cs).</summary>
        public void Sagome(int cx, int cz, System.Action<Campo, List<Vector2>> usa)
        {
            if (cx <= m_cx0 || cz <= m_cz0 || cx >= m_cx0 + m_ncx - 1 || cz >= m_cz0 + m_ncz - 1) return;
            Vector2 c = Centro(cx, cz);
            var lati = Confini(cx, cz, c);
            List<Vector2> giro = new List<Vector2>(10), nuovo = new List<Vector2>(10);
            Ognuno(cx, cz, (campo, _) =>
            {
                giro.Clear();
                giro.Add(campo.Punto(-campo.mezzoU, -campo.mezzoV)); giro.Add(campo.Punto(campo.mezzoU, -campo.mezzoV));
                giro.Add(campo.Punto(campo.mezzoU, campo.mezzoV)); giro.Add(campo.Punto(-campo.mezzoU, campo.mezzoV));
                foreach (var s in lati)
                {
                    nuovo.Clear();
                    for (int i = 0; i < giro.Count; i++)
                    {
                        Vector2 a = giro[i], b = giro[(i + 1) % giro.Count];
                        float da = s.z - s.w - (a.x - c.x) * s.x - (a.y - c.y) * s.y, db = s.z - s.w - (b.x - c.x) * s.x - (b.y - c.y) * s.y;
                        if (da >= 0f) nuovo.Add(a);
                        if (da >= 0f != db >= 0f) nuovo.Add(Vector2.Lerp(a, b, da / (da - db)));
                    }
                    (giro, nuovo) = (nuovo, giro);
                    if (giro.Count < 3) return;
                }
                usa(campo, giro);
            });
        }

        const float Raggio = Lato * 1.1f;   // oltre, nessun punto è della contrada
        Color32 Riga(Color32 k, int r) => Caso(r + k.a * 5, k.a + 1);

        void Misure(int cx, int cz, out Color32 k, out Vector2 u, out Vector2 v, out float alto, out float lungo)
        {
            k = Contrada(cx, cz);
            Color32 misure = Caso(k.a, 0);
            float ang = k.b / 255f * Mathf.PI;
            alto = Mathf.Lerp(40f, 95f, misure.r / 255f); lungo = Mathf.Lerp(80f, 190f, misure.g / 255f);
            u = new Vector2(Mathf.Cos(ang), Mathf.Sin(ang));
            v = new Vector2(-u.y, u.x);
        }

        // ---- muretti a secco: sui confini lunghi dei campi e attorno alle contrade, a pezzi di 25-65 m; dove il pezzo
        // manca c'è un varco (i confini corti sono sempre aperti: da una parte o dall'altra si esce)

        public struct Muro
        {
            public Vector2 a, b;
            public int linea;               // uguale per tutti i pezzi della stessa fila: stessa altezza, stesso stato
            public int tinta;               // uguale per tutta la contrada: meno disegni diversi
            public char giuntoA, giuntoB;   // con che giunto comincia e finisce: i pezzi di fila combaciano
            public bool testaA, testaB;     // il muretto finisce qui
        }

        const float PezzoStriscia = 45f, PezzoBordo = 38f;
        const int SogliaStriscia = 140, SogliaBordo = 102;   // su 255: circa il 45% e il 60% dei pezzi c'è

        public static Vector2Int ContradaDi(Vector2 p) => new Vector2Int(Mathf.FloorToInt(p.x / Lato), Mathf.FloorToInt(p.y / Lato));

        /// <summary>I muretti di una contrada. Quelli in comune fra due contrade li dà una sola delle due.</summary>
        public void Muri(int cx, int cz, List<Muro> lista)
        {
            if (cx <= m_cx0 || cz <= m_cz0 || cx >= m_cx0 + m_ncx - 1 || cz >= m_cz0 + m_ncz - 1) return;
            Vector2 c = Centro(cx, cz);
            var somme = new List<int>();
            var lati = Confini(cx, cz, c, somme);
            Misure(cx, cz, out Color32 k, out Vector2 u, out Vector2 v, out float alto, out _);

            int r1 = Mathf.CeilToInt(Raggio / alto);
            for (int r = -r1; r <= r1; r++)
                Fila(lista, lati, -1, c, c + v * ((r + Scarto(Riga(k, r))) * alto), u, PezzoStriscia, SogliaStriscia, r * 23, k.a * 7 + 90);

            for (int i = 0; i < lati.Count; i++)
            {
                Vector2 fuori = new Vector2(lati[i].x, lati[i].y);
                bool stradella = lati[i].w > 0f, giro = fuori.x < 0f;   // la stessa fila vista dalle due contrade ha lo stesso verso
                if (giro && !stradella) continue;                       // la mette la contrada accanto
                Vector2 lungo = giro ? new Vector2(fuori.y, -fuori.x) : new Vector2(-fuori.y, fuori.x);
                Fila(lista, lati, i, c, c + fuori * (lati[i].z - lati[i].w), lungo, PezzoBordo, SogliaBordo,
                    somme[i] * 7 + (giro ? 31 : 0), somme[i] * 3 + 60);
            }
        }

        /// <summary>I pezzi di una fila (punto o, direzione d) che stanno dentro la contrada.</summary>
        void Fila(List<Muro> lista, List<Vector4> lati, int salta, Vector2 c, Vector2 o, Vector2 d, float passo, int soglia, int a, int b)
        {
            float t0 = -Raggio, t1 = Raggio;
            for (int i = 0; i < lati.Count; i++)
            {
                if (i == salta) continue;
                var s = lati[i];
                float resta = s.z - s.w - (o.x - c.x) * s.x - (o.y - c.y) * s.y, verso = d.x * s.x + d.y * s.y;
                if (Mathf.Abs(verso) < 1e-5f) { if (resta < 0f) return; }
                else if (verso > 0f) t1 = Mathf.Min(t1, resta / verso);
                else t0 = Mathf.Max(t0, resta / verso);
            }
            if (t1 - t0 < 3f) return;
            for (int n = Mathf.FloorToInt(t0 / passo) - 1; n <= Mathf.CeilToInt(t1 / passo); n++)
            {
                Color32 q = Caso(n + a, b), dopo = Caso(n + 1 + a, b);
                if (q.a <= soglia) continue;
                float da = (n + Scarto(q)) * passo, fino = (n + 1 + Scarto(dopo)) * passo;
                bool tagliaA = da < t0, tagliaB = fino > t1;
                da = Mathf.Max(da, t0); fino = Mathf.Min(fino, t1);
                if (fino - da < 1.5f) continue;
                lista.Add(new Muro
                {
                    a = o + d * da, b = o + d * fino, linea = a * 131 + b * 7919, tinta = b,
                    giuntoA = "abc"[q.b % 3], giuntoB = "abc"[dopo.b % 3],
                    testaA = tagliaA || Caso(n - 1 + a, b).a <= soglia, testaB = tagliaB || dopo.a <= soglia,
                });
            }
        }

        static float Scarto(Color32 c) => (c.r / 255f - 0.5f) * Storte;
    }
}
