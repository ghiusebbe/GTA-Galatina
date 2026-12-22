using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La riva: il fianco della terra verso il mare, lungo la linea di costa. Quattro tipi (li decide Tools/porti.py nei
    /// paesi, la mappa dei suoli fuori): banchina = muro di pietra col cordolo, scoglio = roccia che scende in acqua,
    /// massi = come lo scoglio ma sotto una scogliera di blocchi (i blocchi li mette Porti), spiaggia = sabbia che scende
    /// piano fino al fondale. Davanti a tutte, una striscia di schiuma a pelo d'acqua.
    /// La linea va percorsa con la terra a sinistra, come la costa di OpenStreetMap.
    /// </summary>
    public static class Riva
    {
        public const string Scoglio = "scoglio", Spiaggia = "spiaggia", Banchina = "banchina", Massi = "massi";
        const float Acqua = -0.6f;

        /// <summary>Un tratto di costa dello stesso tipo (x, z della mappa).</summary>
        public class Tratto { public string tipo; public List<Vector2> punti = new List<Vector2>(); }

        /// <summary>Dove finisce la terra dietro la linea di costa: il resto lo copre la striscia della riva.</summary>
        public static float Rientro(string tipo) => tipo == Banchina ? 1f : tipo == Spiaggia ? 2.5f : 1.6f;

        // Sezioni, da terra verso il mare: metri dalla linea (positivo = in mare), quota, quanto segue il terreno,
        // quanto è irregolare, coordinata della texture.
        static readonly float[][] s_scoglio =
        {
            new[] { -4.2f, 0.010f, 1f, 0f, 0f }, new[] { -2.4f, 0.06f, 1f, 0.22f, 0.14f }, new[] { -0.7f, 0.10f, 1f, 0.42f, 0.28f },
            new[] { 0.8f, -0.20f, 0.8f, 0.34f, 0.42f }, new[] { 1.9f, -0.72f, 0.35f, 0.26f, 0.55f }, new[] { 3.6f, -1.60f, 0f, 0.30f, 0.75f },
            new[] { 5.6f, -3.20f, 0f, 0f, 1f },
        };
        static readonly float[][] s_massi =
        {
            new[] { -3.0f, 0.012f, 1f, 0f, 0f }, new[] { -1.6f, 0.02f, 1f, 0.05f, 0.14f }, new[] { 0f, -0.05f, 1f, 0.12f, 0.30f },
            new[] { 1.8f, -0.62f, 0.4f, 0.18f, 0.52f }, new[] { 4.4f, -1.70f, 0f, 0.25f, 0.75f }, new[] { 6.8f, -3.20f, 0f, 0f, 1f },
        };
        static readonly float[][] s_spiaggia =
        {
            new[] { -5f, 0.012f, 1f, 0f, 0f }, new[] { -2f, 0.012f, 1f, 0.02f, 0.08f }, new[] { 0f, -0.13f, 1f, 0.03f, 0.18f },
            new[] { 2f, -0.36f, 0.8f, 0.03f, 0.30f }, new[] { 4f, -0.58f, 0.4f, 0.03f, 0.43f }, new[] { 6.5f, -0.80f, 0f, 0.04f, 0.55f },
            new[] { 12f, -1.25f, 0f, 0.05f, 0.70f }, new[] { 20f, -2.0f, 0f, 0.05f, 0.85f }, new[] { 30f, -3.10f, 0f, 0f, 1f },
        };
        static float[][] Sezione(string tipo) => tipo == Spiaggia ? s_spiaggia : tipo == Massi ? s_massi : s_scoglio;

        struct Stazione { public Vector2 p, n; public float s; }

        /// <summary>Costruisce la riva di una catena di tratti (ognuno comincia dove finisce il precedente).</summary>
        /// <param name="terra">dove mettere un tipo di riva (materiale e zona)</param>
        /// <param name="schiuma">null = niente schiuma (acque chiuse)</param>
        /// <param name="passo">1 nei paesi; fuori la costa è in scala e bastano punti più radi</param>
        /// <param name="dietro">metri in più coperti verso terra (il bordo frastagliato della terra in scala)</param>
        /// <param name="lastroni">larghezza del piano di pietra dietro il bordo delle banchine (nei moletti: metà molo)</param>
        public static void Costruisci(List<Tratto> tratti, System.Func<string, Vector2, MeshBuilder> terra,
            System.Func<Vector2, MeshBuilder> schiuma, float passo = 1f, float dietro = 0f, float lastroni = 2.6f)
        {
            // catene: i tratti attaccati si percorrono insieme, così le strisce non si aprono dove il tipo cambia
            int da = 0;
            while (da < tratti.Count)
            {
                int a = da + 1;
                while (a < tratti.Count && (tratti[a].punti[0] - tratti[a - 1].punti[tratti[a - 1].punti.Count - 1]).sqrMagnitude < 0.01f) a++;
                Catena(tratti.GetRange(da, a - da), terra, schiuma, passo, dietro, lastroni);
                da = a;
            }
        }

        static void Catena(List<Tratto> tratti, System.Func<string, Vector2, MeshBuilder> terra, System.Func<Vector2, MeshBuilder> schiuma, float passo, float dietro, float lastroni)
        {
            // fuori dai paesi la terra arriva proprio sulla linea: la discesa comincia un po' più in là, se no ne uscirebbe il bordo
            float oltre = passo > 1f ? 0.9f : 0f;
            // punti di tutta la catena e tipo di ogni lato
            var p = new List<Vector2>();
            var tipo = new List<string>();
            foreach (var t in tratti)
                for (int i = 0; i < t.punti.Count; i++)
                {
                    if (p.Count > 0 && (p[p.Count - 1] - t.punti[i]).sqrMagnitude < 0.0025f) continue;
                    if (p.Count > 0) tipo.Add(t.tipo);
                    p.Add(t.punti[i]);
                }
            if (p.Count < 2) return;
            bool chiusa = p.Count > 3 && (p[0] - p[p.Count - 1]).sqrMagnitude < 0.01f;
            var lung = new float[p.Count];
            for (int i = 1; i < p.Count; i++) lung[i] = lung[i - 1] + (p[i] - p[i - 1]).magnitude;
            float tot = lung[p.Count - 1];

            Vector2 Su(float s)   // il punto a s metri dall'inizio (oltre gli estremi si gira, o si prosegue dritti)
            {
                if (chiusa) { s %= tot; if (s < 0f) s += tot; }
                int lo = 0, hi = p.Count - 1;
                while (hi - lo > 1) { int m = (lo + hi) / 2; if (lung[m] <= s) lo = m; else hi = m; }
                float l = Mathf.Max(lung[hi] - lung[lo], 1e-4f);
                return p[lo] + (p[hi] - p[lo]) * ((s - lung[lo]) / l);
            }
            Vector2 Destra(Vector2 d) { d.Normalize(); return new Vector2(d.y, -d.x); }

            for (int i = 0; i + 1 < p.Count;)
            {
                string k = tipo[i];
                int j = i;
                while (j + 1 < p.Count - 1 && tipo[j + 1] == k) j++;
                // da i a j lo stesso tipo: le stazioni, coi vertici veri della linea sempre dentro
                var st = new List<Stazione>();
                float lato = (k == Banchina ? 7f : k == Spiaggia ? 4f : 2.4f) * passo;
                for (int q = i; q <= j; q++)
                {
                    int n = Mathf.Max(1, Mathf.CeilToInt((lung[q + 1] - lung[q]) / lato));
                    for (int e = 0; e < n || (q == j && e == n); e++) st.Add(new Stazione { s = Mathf.Lerp(lung[q], lung[q + 1], (float)e / n) });
                }
                float finestra = (k == Spiaggia ? 9f : 3f) * passo;
                for (int e = 0; e < st.Count; e++)
                {
                    var x = st[e];
                    x.p = Su(x.s);
                    if (k == Banchina)
                    {
                        // spigolo vivo: la normale a metà fra i due lati, allungata perché i lati restino paralleli
                        Vector2 n1 = Destra(x.p - Su(x.s - 0.05f)), n2 = Destra(Su(x.s + 0.05f) - x.p);
                        if (!chiusa && x.s < 0.05f) n1 = n2;
                        if (!chiusa && x.s > tot - 0.05f) n2 = n1;
                        Vector2 m = n1 + n2;
                        x.n = m.sqrMagnitude < 0.02f ? n1 : m / Mathf.Max(m.sqrMagnitude * 0.5f, 0.35f);
                    }
                    else x.n = Destra(Su(x.s + finestra) - Su(x.s - finestra));
                    st[e] = x;
                }
                // a pezzi di una cinquantina di metri: ognuno finisce nella sua zona della mappa
                int per = Mathf.Max(4, Mathf.RoundToInt(48f * passo / lato));
                for (int e = 0; e + 1 < st.Count; e += per)
                {
                    int f = Mathf.Min(st.Count - 1, e + per);
                    var pezzo = st.GetRange(e, f - e + 1);
                    Vector2 qui = pezzo[pezzo.Count / 2].p;
                    if (k == Banchina) Muro(pezzo, terra(k, qui), lastroni);
                    else Pendio(pezzo, Sezione(k), terra(k, qui), k == Spiaggia ? 6f : 5f, dietro, k == Spiaggia ? oltre * 2.2f : oltre, e == 0, f == st.Count - 1);
                    if (schiuma != null) Schiuma(pezzo, k, schiuma(qui));
                }
                i = j + 1;
            }
        }

        static Vector3 In3(Vector2 p, float y) => new Vector3(p.x, y, p.y);

        /// <summary>Scogli e spiagge: una superficie sola, con le normali morbide.</summary>
        static void Pendio(List<Stazione> st, float[][] sez, MeshBuilder mb, float metriTex, float dietro, float oltre, bool tappoDa, bool tappoA)
        {
            int w = sez.Length, off = mb.vertices.Count;
            foreach (var x in st)
                for (int k = 0; k < w; k++)
                {
                    float o = sez[k][0], irr = sez[k][3];
                    bool aTerra = o < 0f;
                    o += oltre;
                    if (k == 0) o -= dietro;
                    Vector2 q = x.p + x.n * o;
                    if (irr > 0.1f) { float r = Rumore(q * 0.31f + new Vector2(9f, 40f)) - 0.5f; q += x.n * (r * irr * 3.2f); }
                    float y = sez[k][1] + irr * 2f * (Rumore(q * 0.42f) * 0.65f + Rumore(q * 1.13f) * 0.35f - (aTerra ? 0.3f : 0.5f));
                    if (aTerra) y = Mathf.Max(y, 0.015f);   // sotto c'è la terra: non deve bucare la roccia
                    y += Rilievo.QuotaBassa(q.x, q.y) * sez[k][2];
                    mb.vertices.Add(In3(q, y));
                    mb.normals.Add(Vector3.zero);
                    mb.uvs.Add(new Vector2(x.s / metriTex, sez[k][4]));
                }
            for (int s = 0; s + 1 < st.Count; s++)
                for (int k = 0; k + 1 < w; k++)
                {
                    int a = off + s * w + k, b = a + w;
                    Tri(mb, a, b, b + 1);
                    Tri(mb, a, b + 1, a + 1);
                }
            for (int i = off; i < mb.normals.Count; i++) mb.normals[i] = mb.normals[i].sqrMagnitude > 1e-8f ? mb.normals[i].normalized : Vector3.up;
            // dove il tipo cambia si vede di lato: la sezione si chiude
            if (tappoDa) Tappo(mb, off, w, false);
            if (tappoA) Tappo(mb, off + (st.Count - 1) * w, w, true);
        }

        static void Tri(MeshBuilder mb, int a, int b, int c)
        {
            Vector3 n = Vector3.Cross(mb.vertices[b] - mb.vertices[a], mb.vertices[c] - mb.vertices[a]);
            mb.normals[a] += n; mb.normals[b] += n; mb.normals[c] += n;
            mb.triangles.Add(a); mb.triangles.Add(b); mb.triangles.Add(c);
        }

        static void Tappo(MeshBuilder mb, int off, int w, bool fine)
        {
            Vector3 a = mb.vertices[off], z = mb.vertices[off + w - 1];
            Vector3 n = Vector3.Cross(Vector3.up, z - a).normalized * (fine ? -1f : 1f);
            int o = mb.vertices.Count;
            mb.vertices.Add(new Vector3(a.x, -3.2f, a.z)); mb.normals.Add(n); mb.uvs.Add(new Vector2(0f, 1f));
            for (int k = 0; k < w; k++) { mb.vertices.Add(mb.vertices[off + k]); mb.normals.Add(n); mb.uvs.Add(new Vector2(k * 0.2f, mb.uvs[off + k].y)); }
            for (int k = 1; k < w; k++)
            {
                mb.triangles.Add(o); mb.triangles.Add(o + (fine ? k + 1 : k)); mb.triangles.Add(o + (fine ? k : k + 1));
            }
        }

        /// <summary>Banchina: lastroni, cordolo rialzato di 5 cm, muro fino al fondale. Spigoli vivi.</summary>
        static void Muro(List<Stazione> st, MeshBuilder mb, float largo)
        {
            for (int s = 0; s + 1 < st.Count; s++)
            {
                Stazione a = st[s], b = st[s + 1];
                float qa = Rilievo.QuotaBassa(a.p.x, a.p.y), qb = Rilievo.QuotaBassa(b.p.x, b.p.y);
                float ua = a.s * 0.25f, ub = b.s * 0.25f;
                Vector3 P(Stazione x, float o, float y) => In3(x.p + x.n * o, y);
                float ia = Rilievo.QuotaBassa(a.p.x - a.n.x * largo, a.p.y - a.n.y * largo), ib = Rilievo.QuotaBassa(b.p.x - b.n.x * largo, b.p.y - b.n.y * largo);
                Faccia(mb, P(a, -largo, ia + 0.022f), P(b, -largo, ib + 0.022f), P(b, -0.5f, qb + 0.022f), P(a, -0.5f, qa + 0.022f), ua, ub, 0.63f + 0.365f * (largo - 0.5f) / 2.1f, 0.63f);
                Faccia(mb, P(a, -0.5f, qa + 0.022f), P(b, -0.5f, qb + 0.022f), P(b, -0.5f, qb + 0.072f), P(a, -0.5f, qa + 0.072f), ua, ub, 0.61f, 0.625f);
                Faccia(mb, P(a, -0.5f, qa + 0.072f), P(b, -0.5f, qb + 0.072f), P(b, 0f, qb + 0.072f), P(a, 0f, qa + 0.072f), ua, ub, 0.622f, 0.505f);
                Faccia(mb, P(a, 0f, qa + 0.072f), P(b, 0f, qb + 0.072f), P(b, 0f, -3.1f), P(a, 0f, -3.1f), ua, ub, 0.5f, 0.002f);
            }
        }

        static void Faccia(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d, float u0, float u1, float v0, float v1)
        {
            Vector3 n = Vector3.Cross(b - a, c - a).normalized;
            int o = mb.vertices.Count;
            mb.vertices.Add(a); mb.vertices.Add(b); mb.vertices.Add(c); mb.vertices.Add(d);
            for (int i = 0; i < 4; i++) mb.normals.Add(n);
            mb.uvs.Add(new Vector2(u0, v0)); mb.uvs.Add(new Vector2(u1, v0)); mb.uvs.Add(new Vector2(u1, v1)); mb.uvs.Add(new Vector2(u0, v1));
            mb.triangles.Add(o); mb.triangles.Add(o + 1); mb.triangles.Add(o + 2);
            mb.triangles.Add(o); mb.triangles.Add(o + 2); mb.triangles.Add(o + 3);
        }

        /// <summary>Striscia a pelo d'acqua: v = 0 a riva, 1 dove la schiuma è finita. Lungo le banchine parte da 0,45: poca.</summary>
        static void Schiuma(List<Stazione> st, string tipo, MeshBuilder mb)
        {
            float da = tipo == Spiaggia ? 2.4f : tipo == Banchina ? 0f : 0.6f, a = tipo == Spiaggia ? 11f : tipo == Banchina ? 1.3f : tipo == Massi ? 5.8f : 5f;
            float v0 = tipo == Banchina ? 0.45f : 0f;
            int off = mb.vertices.Count;
            foreach (var x in st)
                for (int k = 0; k < 2; k++)
                {
                    mb.vertices.Add(In3(x.p + x.n * (k == 0 ? da : a), Acqua + 0.02f));
                    mb.normals.Add(Vector3.up);
                    mb.uvs.Add(new Vector2(x.s, k == 0 ? v0 : 1f));
                }
            for (int s = 0; s + 1 < st.Count; s++)
            {
                int q = off + s * 2;
                mb.triangles.Add(q); mb.triangles.Add(q + 2); mb.triangles.Add(q + 3);
                mb.triangles.Add(q); mb.triangles.Add(q + 3); mb.triangles.Add(q + 1);
            }
        }

        /// <summary>Contorno di un molo o di un pennello largo <paramref name="mezzo"/>*2 attorno al suo asse, con la terra a sinistra.</summary>
        public static Tratto Contorno(List<Vector2> asse, float mezzo, string tipo)
        {
            var t = new Tratto { tipo = tipo };
            int n = asse.Count;
            Vector2 Normale(int i)
            {
                Vector2 d1 = i > 0 ? (asse[i] - asse[i - 1]).normalized : (asse[1] - asse[0]).normalized;
                Vector2 d2 = i < n - 1 ? (asse[i + 1] - asse[i]).normalized : d1;
                Vector2 m = new Vector2(d1.y + d2.y, -d1.x - d2.x);
                return m / Mathf.Max(m.sqrMagnitude * 0.5f, 0.5f);
            }
            for (int i = 0; i < n; i++) t.punti.Add(asse[i] + Normale(i) * mezzo);
            for (int i = n - 1; i >= 0; i--) t.punti.Add(asse[i] - Normale(i) * mezzo);
            t.punti.Add(t.punti[0]);
            return t;
        }

        /// <summary>Rumore morbido 0..1, sempre uguale nello stesso punto.</summary>
        static float Rumore(Vector2 p)
        {
            int x = Mathf.FloorToInt(p.x), y = Mathf.FloorToInt(p.y);
            float fx = p.x - x, fy = p.y - y;
            fx = fx * fx * (3f - 2f * fx); fy = fy * fy * (3f - 2f * fy);
            return Mathf.Lerp(Mathf.Lerp(Nodo(x, y), Nodo(x + 1, y), fx), Mathf.Lerp(Nodo(x, y + 1), Nodo(x + 1, y + 1), fx), fy);
        }

        static float Nodo(int x, int y)
        {
            unchecked
            {
                uint h = (uint)x * 374761393u + (uint)y * 668265263u;
                h = (h ^ (h >> 13)) * 1274126177u;
                return ((h ^ (h >> 16)) & 0xFFFF) / 65535f;
            }
        }
    }
}
