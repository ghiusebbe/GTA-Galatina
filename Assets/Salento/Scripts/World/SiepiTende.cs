using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Forme delle siepi e delle tende dei negozi, aggiunte a un MeshBuilder. Tutto quello che cambia da una all'altra
    /// (gobbe, righe, forma, orlo) nasce dalla posizione: stesso posto, stessa siepe e stessa tenda.
    /// </summary>
    public static class SiepiTende
    {
        // profili delle siepi: x = quota della larghezza (da un lato all'altro), y = quota dell'altezza
        static readonly Vector2[] s_squadrata =
        {
            new Vector2(-0.40f, 0f), new Vector2(-0.49f, 0.22f), new Vector2(-0.50f, 0.58f), new Vector2(-0.46f, 0.86f), new Vector2(-0.30f, 1f),
            new Vector2(0.30f, 1f), new Vector2(0.46f, 0.86f), new Vector2(0.50f, 0.58f), new Vector2(0.49f, 0.22f), new Vector2(0.40f, 0f),
        };
        static readonly Vector2[] s_tonda =
        {
            new Vector2(-0.36f, 0f), new Vector2(-0.48f, 0.22f), new Vector2(-0.49f, 0.50f), new Vector2(-0.38f, 0.78f), new Vector2(-0.16f, 0.98f),
            new Vector2(0.16f, 0.98f), new Vector2(0.38f, 0.78f), new Vector2(0.49f, 0.50f), new Vector2(0.48f, 0.22f), new Vector2(0.36f, 0f),
        };
        // come cresce ogni specie (SalentoMaterials.Specie): 0 potata squadrata, 1 bombata, 2 a cespugli
        static readonly int[] s_forma = { 0, 0, 1, 1, 2, 2, 1, 0 };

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

        /// <summary>Siepe da a a b (al piede): corpo pieno di foglie e ciuffi ritagliati lungo gli spigoli di sopra. La forma
        /// dipende dalla specie; la texture è di 2 m x 2 m. 'corpo' può essere solido, i ciuffi vanno fra i dettagli.</summary>
        public static void AddSiepe(SalentoMaterials mats, MeshBatcher corpo, MeshBatcher dettagli, Vector3 a, Vector3 b, float largo, float alto, int specie)
        {
            var orlo = mats.SiepeOrlo;
            AddSiepe(corpo.Get(mats.Siepe(specie)), orlo != null ? dettagli.Get(orlo) : null, a, b, largo, alto, specie);
        }

        public static void AddSiepe(MeshBuilder mb, MeshBuilder orlo, Vector3 a, Vector3 b, float largo, float alto, int specie)
        {
            Vector3 d = b - a;
            float lungo = d.magnitude;
            if (lungo < 0.05f) return;
            d /= lungo;
            Vector3 lato = Vector3.Cross(Vector3.up, d).normalized;
            int forma = s_forma[specie];
            var profilo = forma == 0 ? s_squadrata : s_tonda;
            int n = profilo.Length;
            // le siepi lunghe dei parchi hanno anelli più radi: ce ne sono chilometri
            float passo = Mathf.Min(forma == 2 ? (lungo > 4f ? 0.5f : 0.35f) : lungo > 4f ? 1f : 0.6f, Mathf.Max(0.2f, alto * (lungo > 4f ? 1f : 0.5f)));
            int pezzi = Mathf.Max(2, Mathf.CeilToInt(lungo / passo));
            float gobba = Mathf.Min(0.09f, 0.12f * Mathf.Min(largo, alto));
            // cespugli di 1,2 m o poco meno, interi da una testa all'altra
            float cespugli = Mathf.Max(1, Mathf.RoundToInt(lungo / Mathf.Min(1.2f, alto * 1.1f)));
            float stretta = Mathf.Min(0.18f, lungo * 0.12f);          // in testa la siepe si arrotonda
            int anelli = pezzi + 3, primo = mb.vertices.Count;        // due anelli in più, stretti, per le teste
            for (int k = 0; k < anelli; k++)
            {
                bool testa = k == 0 || k == anelli - 1;
                float t = k == 0 ? 0f : k == anelli - 1 ? lungo : Mathf.Lerp(stretta, lungo - stretta, (k - 1f) / pezzi);
                float vuoto = forma == 2 ? 1f - Mathf.Abs(Mathf.Sin(Mathf.PI * cespugli * t / lungo)) : 0f, onda = 1f - vuoto * vuoto;
                float kx = testa ? 0.70f : 0.82f + 0.18f * onda, ky = testa ? 0.80f : 0.84f + 0.16f * onda;
                // ogni tratto è alto un po' a modo suo
                if (!testa) ky *= 0.95f + 0.08f * Caso(a.x + d.x * t, 7f, a.z + d.z * t);
                Vector3 c = a + d * t;
                float v = 0f;
                for (int i = 0; i < n; i++)
                {
                    Vector2 q = profilo[i];
                    Vector3 p = c + lato * (q.x * largo * kx) + Vector3.up * (q.y * alto * ky);
                    // verso della luce: di lato a metà, in su in cima, un po' in giù al piede (che così resta in ombra)
                    Vector3 fuori = (lato * (q.x * 2f) + Vector3.up * (q.y * q.y * 1.3f - 0.35f * (1f - q.y))).normalized;
                    if (i > 0 && i < n - 1) p += fuori * ((Caso(p.x, p.y, p.z) - 0.5f) * 2f * gobba);
                    if (testa) fuori = (fuori + d * (k == 0 ? -1.2f : 1.2f)).normalized;
                    if (i > 0) v += (new Vector2(q.x * largo, q.y * alto) - new Vector2(profilo[i - 1].x * largo, profilo[i - 1].y * alto)).magnitude;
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
                    mb.uvs.Add(new Vector2(profilo[i].x * largo * 0.5f, profilo[i].y * alto * 0.5f));
                }
                for (int i = 1; i + 1 < n; i++)
                {
                    mb.triangles.Add(nuovo); mb.triangles.Add(nuovo + (e == 0 ? i : i + 1)); mb.triangles.Add(nuovo + (e == 0 ? i + 1 : i));
                }
            }
            if (orlo == null) return;

            // ciuffi: due strisce lungo gli spigoli di sopra, piegate in fuori, visibili dai due lati
            float ciuffo = Mathf.Min(0.24f, alto * 0.42f), v0 = 1f - (specie + 0.98f) / 8f, v1 = 1f - (specie + 0.04f) / 8f;
            float u0 = Caso(a.x, 3f, a.z);
            foreach (int i in new[] { n / 2 - 1, n / 2 })
                foreach (bool dentro in new[] { false, true })
                {
                    int da = orlo.vertices.Count;
                    for (int k = 0; k < anelli; k++)
                    {
                        Vector3 p = mb.vertices[primo + k * n + i], fuori = mb.normals[primo + k * n + i];
                        Vector3 su = (Vector3.up + lato * (i < n / 2 ? -0.55f : 0.55f)).normalized;
                        float u = u0 + (i < n / 2 ? 0f : 0.37f) + mb.uvs[primo + k * n + i].x;
                        orlo.vertices.Add(p - su * 0.03f); orlo.vertices.Add(p + su * ciuffo);
                        orlo.normals.Add(fuori); orlo.normals.Add(fuori);
                        orlo.uvs.Add(new Vector2(u, v0)); orlo.uvs.Add(new Vector2(u, v1));
                    }
                    for (int k = 0; k + 1 < anelli; k++)
                    {
                        int p = da + k * 2;
                        orlo.triangles.Add(p); orlo.triangles.Add(p + (dentro ? 3 : 1)); orlo.triangles.Add(p + (dentro ? 1 : 3));
                        orlo.triangles.Add(p); orlo.triangles.Add(p + (dentro ? 2 : 3)); orlo.triangles.Add(p + (dentro ? 3 : 2));
                    }
                }
        }

        /// <summary>
        /// Tenda di negozio, scelta dal seme fra i disegni (unita, orlo chiaro, righe larghe, strette o doppie, fascia, bordi),
        /// le forme (telo inclinato, cappottina, spiovente spezzato) e gli orli (dritto, a smerli, a punte, a merli).
        /// c = attacco al muro in mezzo alla tenda, lungo = verso del muro, fuori = verso la strada (unitari);
        /// colore e righe = dove finiscono i pezzi dei due colori. Nella texture "tenda" il telo nuovo sta nella metà alta e
        /// quello vecchio nella metà bassa; v scende dal muro all'orlo. Dice se è chiusa ai lati (e non ha bisogno dei bracci).
        /// </summary>
        public static bool AddTenda(MeshBuilder colore, MeshBuilder righe, Vector3 c, Vector3 lungo, Vector3 fuori,
            float mezza, float sporge, float scende, float mantovana, int seme)
        {
            int disegno = seme % 10;           // 0 unita, 1 orlo chiaro, 2-4 righe larghe, 5-6 strette, 7 doppie, 8 fascia, 9 bordi
            int forma = seme / 10 % 5;         // 0-2 telo inclinato, 3 cappottina, 4 spiovente spezzato
            int orloDi = seme / 50 % 6;        // 0-1 dritto, 2-3 smerli, 4 punte, 5 merli
            bool vecchia = seme / 300 % 5 < 2, chiusa = forma >= 3;
            float passo = disegno == 5 || disegno == 6 ? (mezza > 2f ? 0.22f : 0.16f) : (mezza > 2f ? 0.36f : 0.27f);
            int n = Mathf.Max(3, Mathf.RoundToInt(mezza * 2f / passo));
            if (n % 2 == 0) n++;                                 // dispari: ai due bordi c'è lo stesso colore

            // profilo dal muro all'orlo: x = quanto sporge, y = quanto scende
            Vector2[] prof = forma == 3
                ? new[] { Vector2.zero, new Vector2(0.50f, 0.13f), new Vector2(0.87f, 0.50f), Vector2.one }
                : forma == 4 ? new[] { Vector2.zero, new Vector2(0.72f, 0.28f), Vector2.one }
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
            float dente = orloDi < 2 ? 0f : mantovana * (orloDi == 5 ? 0.38f : 0.45f), dritta = mantovana - dente;
            float base0 = vecchia ? 0.49f : 0.99f, scala = -0.48f / (tot + mantovana);
            float V(float m) => base0 + m * scala;
            // la texture è larga 2 m; ogni tenda parte da un punto diverso
            float u0 = (seme % 17) / 17f;
            float U(float x) => u0 + x * 0.5f;
            Vector3 orlo = pt[pt.Length - 1], giu = Vector3.down;

            // strisce verticali: dove finisce ognuna (da 0 a 1); le pari sono del colore, le dispari chiare
            var fine = new System.Collections.Generic.List<float>();
            if (disegno >= 2 && disegno <= 6)
                for (int k = 1; k <= n; k++) fine.Add(k / (float)n);
            else if (disegno == 7)
            {
                int gruppi = Mathf.Max(2, Mathf.RoundToInt(mezza * 2f / 0.62f));      // due righine chiare ogni 60 cm
                for (int k = 0; k < gruppi; k++)
                    foreach (float q in new[] { 0.36f, 0.45f, 0.55f, 0.64f }) fine.Add((k + q) / gruppi);
                fine.Add(1f);
            }
            else if (disegno == 9) { float q = 0.14f / (2f * mezza); fine.Add(q); fine.Add(q * 2f); fine.Add(1f - q * 2f); fine.Add(1f - q); fine.Add(1f); }
            else fine.Add(1f);

            float da = 0f;
            for (int k = 0; k < fine.Count; k++)
            {
                var mb = k % 2 == 1 ? righe : colore;
                float x0 = -mezza + 2f * mezza * da, x1 = -mezza + 2f * mezza * fine[k];
                da = fine[k];
                Vector3 s0 = lungo * x0, s1 = lungo * x1;
                for (int i = 0; i + 1 < pt.Length; i++)
                {
                    if (disegno == 8 && i + 2 == pt.Length)
                    {
                        // fascia chiara poco sopra l'orlo
                        Vector3 f0 = Vector3.Lerp(pt[i], pt[i + 1], 0.45f), f1 = Vector3.Lerp(pt[i], pt[i + 1], 0.80f);
                        float w0 = Mathf.Lerp(vv[i], vv[i + 1], 0.45f), w1 = Mathf.Lerp(vv[i], vv[i + 1], 0.80f);
                        Quad(mb, pt[i] + s0, pt[i] + s1, f0 + s1, f0 + s0, U(x0), U(x1), V(vv[i]), V(w0), fuori + Vector3.up);
                        Quad(righe, f0 + s0, f0 + s1, f1 + s1, f1 + s0, U(x0), U(x1), V(w0), V(w1), fuori + Vector3.up);
                        Quad(mb, f1 + s0, f1 + s1, pt[i + 1] + s1, pt[i + 1] + s0, U(x0), U(x1), V(w1), V(vv[i + 1]), fuori + Vector3.up);
                    }
                    else Quad(mb, pt[i] + s0, pt[i] + s1, pt[i + 1] + s1, pt[i + 1] + s0, U(x0), U(x1), V(vv[i]), V(vv[i + 1]), fuori + Vector3.up);
                }
                if (dente == 0f)
                    Quad(disegno == 1 ? righe : mb, orlo + s0, orlo + s1, orlo + s1 + giu * dritta, orlo + s0 + giu * dritta, U(x0), U(x1), V(tot), V(tot + dritta), fuori);
            }
            if (dente > 0f)
            {
                // mantovana a denti: ogni dente porta con sé il suo pezzo dritto, così non restano fessure
                bool alterna = disegno >= 2 && disegno <= 6;
                for (int k = 0; k < n; k++)
                {
                    var mb = disegno == 1 || alterna && k % 2 == 1 ? righe : colore;
                    float x0 = -mezza + 2f * mezza * k / n, x1 = -mezza + 2f * mezza * (k + 1) / n;
                    Vector3 s0 = lungo * x0, s1 = lungo * x1, r = orlo + giu * dritta, f = r + giu * dente;
                    Quad(mb, orlo + s0, orlo + s1, r + s1, r + s0, U(x0), U(x1), V(tot), V(tot + dritta), fuori);
                    if (orloDi == 5 && k % 2 == 1) continue;                          // merli: un dente sì e uno no
                    float q = orloDi == 5 ? 0f : orloDi == 4 ? 0.47f : 0.20f;         // quanto si stringe in basso
                    Quad(mb, r + s0, r + s1, f + lungo * Mathf.Lerp(x0, x1, 1f - q), f + lungo * Mathf.Lerp(x0, x1, q),
                        U(x0), U(x1), V(tot + dritta), V(tot + mantovana), fuori);
                }
            }
            else if (disegno == 0 || disegno == 8)
            {
                // bordino cucito sull'orlo
                Vector3 e0 = orlo + giu * (dritta - 0.035f) + fuori * 0.004f, e1 = e0 + giu * 0.035f;
                Quad(righe, e0 - lungo * mezza, e0 + lungo * mezza, e1 + lungo * mezza, e1 - lungo * mezza, U(-mezza), U(mezza), V(tot + dritta - 0.035f), V(tot + dritta), fuori);
            }

            // da sotto si vede il telo in ombra: tinta unita, senza righe
            Vector3 m0 = lungo * -mezza, m1 = lungo * mezza;
            for (int i = 0; i + 1 < pt.Length; i++)
                Quad(colore, pt[i] + m0, pt[i] + m1, pt[i + 1] + m1, pt[i + 1] + m0, U(-mezza), U(mezza), V(vv[i]), V(vv[i + 1]), -fuori - Vector3.up);
            Quad(colore, orlo + m0, orlo + m1, orlo + m1 + giu * dritta, orlo + m0 + giu * dritta, U(-mezza), U(mezza), V(tot), V(tot + dritta), -fuori);

            // guance, dentro e fuori: cappottina e spezzato sono chiusi fino in basso, il telo inclinato ha un triangolo contro il muro
            Vector3 piede = c - Vector3.up * (chiusa ? scende : scende * 0.72f);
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
            return chiusa;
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
