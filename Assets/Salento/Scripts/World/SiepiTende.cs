using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Forme delle siepi e delle tende dei negozi, aggiunte a un MeshBuilder. Tutto quello che cambia da una all'altra
    /// (gobbe, righe, forma, orlo) nasce dalla posizione: stesso posto, stessa siepe e stessa tenda.
    /// </summary>
    public static class SiepiTende
    {
        // profilo di una siepe potata: x = quota della larghezza (da un lato all'altro), y = quota dell'altezza
        static readonly Vector2[] s_siepe =
        {
            new Vector2(-0.42f, 0f), new Vector2(-0.50f, 0.32f), new Vector2(-0.47f, 0.76f), new Vector2(-0.26f, 1f),
            new Vector2(0.26f, 1f), new Vector2(0.47f, 0.76f), new Vector2(0.50f, 0.32f), new Vector2(0.42f, 0f),
        };

        static float Caso(float x, float y, float z)
        {
            unchecked
            {
                uint h = (uint)(Mathf.RoundToInt(x * 8f) * 73856093 ^ Mathf.RoundToInt(y * 8f) * 83492791 ^ Mathf.RoundToInt(z * 8f) * 19349663);
                h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15;
                return (h & 0xffff) / 65535f;
            }
        }

        /// <summary>Numero intero di un posto, per scegliere fra le varietà.</summary>
        public static int Seme(Vector3 p) => (int)(Caso(p.x, 0f, p.z) * 65535f);

        /// <summary>Siepe da a a b (al piede), spigoli tondi e un po' di gobbe; la texture è di 2 m x 2 m.</summary>
        public static void AddSiepe(this MeshBuilder mb, Vector3 a, Vector3 b, float largo, float alto)
        {
            Vector3 d = b - a;
            float lungo = d.magnitude;
            if (lungo < 0.05f) return;
            d /= lungo;
            Vector3 lato = Vector3.Cross(Vector3.up, d).normalized;
            int pezzi = Mathf.Max(1, Mathf.CeilToInt(lungo / 0.8f)), n = s_siepe.Length;
            float gobba = Mathf.Min(0.12f, 0.14f * Mathf.Min(largo, alto));
            float stretta = Mathf.Min(0.25f, lungo * 0.15f);          // in testa la siepe si arrotonda
            // due anelli in più, stretti, per le teste
            int anelli = pezzi + 3, primo = mb.vertices.Count;
            for (int k = 0; k < anelli; k++)
            {
                bool testa = k == 0 || k == anelli - 1;
                float t = k == 0 ? 0f : k == anelli - 1 ? lungo : Mathf.Lerp(stretta, lungo - stretta, (k - 1f) / pezzi);
                Vector3 c = a + d * t;
                float v = 0f;
                for (int i = 0; i < n; i++)
                {
                    Vector2 q = s_siepe[i];
                    float x = q.x * largo * (testa ? 0.72f : 1f), y = q.y * alto * (testa ? 0.88f : 1f);
                    Vector3 p = c + lato * x + Vector3.up * y;
                    // da 'fuori' dipendono la gobba e la luce: di lato in basso, in su in cima
                    Vector3 fuori = (lato * (q.x * 2f) + Vector3.up * (q.y * q.y * 1.1f)).normalized;
                    if (i > 0 && i < n - 1) p += fuori * ((Caso(p.x, p.y, p.z) - 0.5f) * (q.y == 1f ? 1.1f : 2f) * gobba);
                    if (testa) fuori = (fuori + d * (k == 0 ? -1.2f : 1.2f)).normalized;
                    if (i > 0) v += (new Vector2(q.x * largo, q.y * alto) - new Vector2(s_siepe[i - 1].x * largo, s_siepe[i - 1].y * alto)).magnitude;
                    mb.vertices.Add(p);
                    mb.normals.Add(fuori);
                    mb.uvs.Add(new Vector2(t * 0.5f, v * 0.5f));
                }
            }
            for (int k = 0; k + 1 < anelli; k++)
                for (int i = 0; i + 1 < n; i++)
                {
                    int p = primo + k * n + i, s = p + n;            // p = questo anello, s = il prossimo
                    mb.triangles.Add(p); mb.triangles.Add(s + 1); mb.triangles.Add(p + 1);
                    mb.triangles.Add(p); mb.triangles.Add(s); mb.triangles.Add(s + 1);
                }
            // teste piatte
            for (int e = 0; e < 2; e++)
            {
                int da = primo + (e == 0 ? 0 : (anelli - 1) * n), nuovo = mb.vertices.Count;
                for (int i = 0; i < n; i++)
                {
                    mb.vertices.Add(mb.vertices[da + i]);
                    mb.normals.Add((d * (e == 0 ? -1f : 1f) + Vector3.up * 0.2f).normalized);
                    mb.uvs.Add(new Vector2(s_siepe[i].x * largo * 0.5f, s_siepe[i].y * alto * 0.5f));
                }
                for (int i = 1; i + 1 < n; i++)
                {
                    mb.triangles.Add(nuovo); mb.triangles.Add(nuovo + (e == 0 ? i : i + 1)); mb.triangles.Add(nuovo + (e == 0 ? i + 1 : i));
                }
            }
        }

        /// <summary>
        /// Tenda di negozio: telo inclinato o a cappottina, a tinta unita o a righe, con la mantovana dritta o a smerli.
        /// c = attacco al muro in mezzo alla tenda, lungo = verso del muro, fuori = verso la strada (unitari);
        /// colore e righe = dove finiscono le strisce dei due colori. Nella texture "tenda" il telo nuovo sta nella metà alta e
        /// quello vecchio nella metà bassa; v scende dal muro all'orlo. Dice se è a cappottina (che non ha bisogno dei bracci).
        /// </summary>
        public static bool AddTenda(MeshBuilder colore, MeshBuilder righe, Vector3 c, Vector3 lungo, Vector3 fuori,
            float mezza, float sporge, float scende, float mantovana, int seme)
        {
            int disegno = seme % 6;                              // 0 tinta unita, 1 unita con l'orlo chiaro, 2-4 righe larghe, 5 righe strette
            bool cappottina = seme / 6 % 3 == 0, smerli = seme / 18 % 5 < 3, vecchia = seme / 90 % 5 < 2;
            float passo = disegno == 5 ? (mezza > 2f ? 0.22f : 0.16f) : (mezza > 2f ? 0.36f : 0.27f);
            int n = Mathf.Max(3, Mathf.RoundToInt(mezza * 2f / passo));
            if (n % 2 == 0) n++;                                 // dispari: ai due bordi c'è lo stesso colore
            bool strisce = disegno >= 2;

            // profilo dal muro all'orlo: x = quanto sporge, y = quanto scende
            Vector2[] prof = cappottina
                ? new[] { Vector2.zero, new Vector2(0.50f, 0.13f), new Vector2(0.87f, 0.50f), Vector2.one }
                : new[] { Vector2.zero, new Vector2(0.52f, 0.56f), Vector2.one };      // il telo fa appena un po' di pancia
            var pt = new Vector3[prof.Length];
            var vv = new float[prof.Length];
            float tot = 0f;
            for (int i = 0; i < prof.Length; i++)
            {
                pt[i] = c + fuori * (prof[i].x * sporge) - Vector3.up * (prof[i].y * scende);
                if (i > 0) tot += (pt[i] - pt[i - 1]).magnitude;
                vv[i] = tot;
            }
            float smerlo = smerli ? mantovana * 0.42f : 0f, dritta = mantovana - smerlo;
            float base0 = vecchia ? 0.49f : 0.99f, scala = -0.48f / (tot + mantovana);
            float V(float m) => base0 + m * scala;
            // la texture è larga 2 m; ogni tenda parte da un punto diverso
            float u0 = (seme % 17) / 17f;
            float U(float x) => u0 + x * 0.5f;
            Vector3 orlo = pt[pt.Length - 1], giu = Vector3.down;

            int fasce = strisce ? n : 1;
            for (int k = 0; k < fasce; k++)
            {
                var mb = strisce && k % 2 == 1 ? righe : colore;
                float x0 = -mezza + 2f * mezza * k / fasce, x1 = -mezza + 2f * mezza * (k + 1) / fasce;
                Vector3 s0 = lungo * x0, s1 = lungo * x1;
                for (int i = 0; i + 1 < pt.Length; i++)
                    Quad(mb, pt[i] + s0, pt[i] + s1, pt[i + 1] + s1, pt[i + 1] + s0, U(x0), U(x1), V(vv[i]), V(vv[i + 1]), fuori + Vector3.up);
                var mbM = disegno == 1 ? righe : mb;
                Quad(mbM, orlo + s0, orlo + s1, orlo + s1 + giu * dritta, orlo + s0 + giu * dritta, U(x0), U(x1), V(tot), V(tot + dritta), fuori);
            }
            if (smerli)
                for (int k = 0; k < n; k++)
                {
                    var mb = disegno == 1 || strisce && k % 2 == 1 ? righe : colore;
                    float x0 = -mezza + 2f * mezza * k / n, x1 = -mezza + 2f * mezza * (k + 1) / n;
                    Vector3 r = orlo + giu * dritta;
                    // mezzo tondo in quattro punti
                    Quad(mb, r + lungo * x0, r + lungo * x1, r + lungo * Mathf.Lerp(x0, x1, 0.78f) + giu * smerlo, r + lungo * Mathf.Lerp(x0, x1, 0.22f) + giu * smerlo,
                        U(x0), U(x1), V(tot + dritta), V(tot + mantovana), fuori);
                }

            // da sotto si vede il telo in ombra: tinta unita, senza righe
            Vector3 m0 = lungo * -mezza, m1 = lungo * mezza;
            for (int i = 0; i + 1 < pt.Length; i++)
                Quad(colore, pt[i] + m0, pt[i] + m1, pt[i + 1] + m1, pt[i + 1] + m0, U(-mezza), U(mezza), V(vv[i]), V(vv[i + 1]), -fuori - Vector3.up);
            Quad(colore, orlo + m0, orlo + m1, orlo + m1 + giu * dritta, orlo + m0 + giu * dritta, U(-mezza), U(mezza), V(tot), V(tot + dritta), -fuori);

            // guance, dentro e fuori: la cappottina è chiusa fino in basso, il telo inclinato ha un triangolo contro il muro
            Vector3 piede = c - Vector3.up * (cappottina ? scende : scende * 0.72f);
            foreach (float lato in new[] { -1f, 1f })
                foreach (float verso in new[] { -1f, 1f })
                {
                    int i0 = colore.vertices.Count;
                    Vector3 s = lungo * (mezza * lato);
                    colore.vertices.Add(piede + s); colore.uvs.Add(new Vector2(U(0f), V(tot * 0.5f)));
                    for (int i = 0; i < pt.Length; i++) { colore.vertices.Add(pt[i] + s); colore.uvs.Add(new Vector2(U(prof[i].x * sporge), V(vv[i]))); }
                    Vector3 nn = lungo * verso;
                    for (int i = 0; i <= pt.Length; i++) colore.normals.Add(nn);
                    for (int i = 1; i < pt.Length; i++)
                    {
                        Vector3 g = Vector3.Cross(colore.vertices[i0 + i] - colore.vertices[i0], colore.vertices[i0 + i + 1] - colore.vertices[i0]);
                        bool dritto = Vector3.Dot(g, nn) > 0f;
                        colore.triangles.Add(i0); colore.triangles.Add(i0 + (dritto ? i : i + 1)); colore.triangles.Add(i0 + (dritto ? i + 1 : i));
                    }
                }
            return cappottina;
        }

        /// <summary>Quadrilatero a-b (sopra) c-d (sotto), girato in modo da vedersi dal lato di 'verso'.</summary>
        static void Quad(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d, float u0, float u1, float v0, float v1, Vector3 verso)
        {
            Vector3 n = Vector3.Cross(b - a, d - a).normalized;
            bool dritto = Vector3.Dot(n, verso) > 0f;
            if (!dritto) n = -n;
            int i = mb.vertices.Count;
            mb.vertices.Add(a); mb.vertices.Add(b); mb.vertices.Add(c); mb.vertices.Add(d);
            for (int k = 0; k < 4; k++) mb.normals.Add(n);
            mb.uvs.Add(new Vector2(u0, v0)); mb.uvs.Add(new Vector2(u1, v0)); mb.uvs.Add(new Vector2(u1, v1)); mb.uvs.Add(new Vector2(u0, v1));
            int p = dritto ? 1 : 2, q = dritto ? 2 : 1, r = dritto ? 2 : 3, s = dritto ? 3 : 2;
            mb.triangles.Add(i); mb.triangles.Add(i + p); mb.triangles.Add(i + q);
            mb.triangles.Add(i); mb.triangles.Add(i + r); mb.triangles.Add(i + s);
        }
    }
}
