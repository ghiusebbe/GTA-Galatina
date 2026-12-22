using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Le spiagge: una superficie di sabbia stesa sopra il terreno e giù fin sul fondale, calcolata dalla distanza dalla linea di
    /// costa. Verso terra la spiaggia è larga qui quindici metri e là trentacinque, con le dune dietro; verso il mare scende piano: ci
    /// si bagna i piedi per una trentina di metri prima di dover nuotare. La linea dell'acqua viene curva da sola, anche dove la
    /// costa in scala fa spigoli. Le spiagge vere dei paesi restano larghe com'erano (la sabbia la stende già TerraPaese): qui ci
    /// sono solo la battigia e il fondale.
    /// Tiene in memoria la superficie: chi posa qualcosa (piante, ombrelloni, barche) chiede qui se c'è sabbia e a che quota.
    /// </summary>
    public static class Spiagge
    {
        /// <summary>Lato dei quadretti: un quinto di quelli del rilievo, con le stesse diagonali. Così la sabbia corre parallela alle
        /// facce del terreno e non lo taglia mai.</summary>
        const float Lato = 5f;
        const float Acqua = -0.6f, Sotto = -3.35f;      // pelo dell'acqua; sotto il fondale piatto (-3)
        const float Raggio = 76f, Dentro = 42f;         // metri dalla linea di costa: fin dove si calcola, verso il mare e verso terra
        /// <summary>Metri dall'inizio della discesa a cui la sabbia va sott'acqua.</summary>
        const float Orlo = 7f;

        // la discesa: metri verso il mare da dove la sabbia comincia a scendere, quota
        static readonly float[] s_dx = { -14f, -6f, -1f, 3f, 7f, 11f, 18f, 28f, 40f, 52f, 61f };
        static readonly float[] s_dy = { 0.30f, 0.24f, 0.06f, -0.22f, -0.60f, -0.92f, -1.20f, -1.55f, -2.10f, -2.70f, Sotto };

        struct Nodo
        {
            public int x, z;
            public float spiaggia, altro;   // metri dalla spiaggia più vicina e dal resto della costa (scogli, banchine)
            public float vicino, fronte;    // il lato di costa più vicino: quant'è lontano, e da che parte sta il punto (positivo = mare)
            public float d;                 // metri dalla linea di costa, positivi in mare
            public float giu;               // metri dall'inizio della discesa
            public float w;                 // metri dal bordo interno della sabbia
            public float y, erba, sabbia;
            public float scavo;             // 1 = sotto una barca ormeggiata
        }

        static readonly Dictionary<long, int> s_dove = new Dictionary<long, int>();
        static Nodo[] s_nodi = new Nodo[0];
        static int s_n;

        static long Chiave(int x, int z) => ((long)x << 32) ^ (uint)z;
        static int Indice(int x, int z) => s_dove.TryGetValue(Chiave(x, z), out int i) ? i : -1;
        static float Liscio(float a, float b, float v) { float t = Mathf.Clamp01((v - a) / (b - a)); return t * t * (3f - 2f * t); }

        static float Discesa(float x)
        {
            int k = 0;
            while (k < s_dx.Length - 2 && s_dx[k + 1] < x) k++;
            return Mathf.Lerp(s_dy[k], s_dy[k + 1], Mathf.InverseLerp(s_dx[k], s_dx[k + 1], x));
        }

        /// <summary>Stende le spiagge di tutta la mappa.</summary>
        /// <param name="tratti">tutta la costa, dei paesi e in scala, con la terra a sinistra</param>
        /// <param name="fuori">metri dal bordo del paese di mare più vicino, negativi dentro</param>
        /// <param name="strada">metri dalla carreggiata più vicina</param>
        /// <param name="occupato">c'è un luogo (che ha già il suo suolo)?</param>
        /// <param name="sabbiosa">dentro un paese: il suolo è già sabbia?</param>
        /// <param name="ormeggi">dove galleggia una barca: lì sotto il fondale è scavato</param>
        /// <param name="schiuma">null = niente schiuma</param>
        public static void Costruisci(List<Riva.Tratto> tratti, System.Func<Vector2, float> fuori, System.Func<Vector2, float> strada,
            System.Func<Vector2, bool> occupato, System.Func<Vector2, bool> sabbiosa, List<Vector2> ormeggi, MeshBuilder terra, MeshBuilder schiuma)
        {
            s_dove.Clear();
            s_nodi = new Nodo[4096];
            s_n = 0;
            foreach (var t in tratti)
                if (t.tipo == Riva.Spiaggia)
                    for (int i = 0; i + 1 < t.punti.Count; i++) Segna(t.punti[i], t.punti[i + 1], true);
            foreach (var t in tratti)
                if (t.tipo != Riva.Spiaggia)
                    for (int i = 0; i + 1 < t.punti.Count; i++) Segna(t.punti[i], t.punti[i + 1], false);

            foreach (var o in ormeggi)
                for (int z = Mathf.CeilToInt((o.y - 14f) / Lato); z * Lato < o.y + 14f; z++)
                    for (int x = Mathf.CeilToInt((o.x - 14f) / Lato); x * Lato < o.x + 14f; x++)
                    {
                        int i = Indice(x, z);
                        if (i >= 0) s_nodi[i].scavo = Mathf.Max(s_nodi[i].scavo, 1f - Liscio(8f, 14f, (new Vector2(x * Lato, z * Lato) - o).magnitude));
                    }

            var liscia = Ammorbidisci();
            var vicinoStrada = new Dictionary<long, bool>();
            for (int i = 0; i < s_n; i++)
            {
                ref var n = ref s_nodi[i];
                if (n.d < -Dentro) { n.y = Sotto; n.w = -99f; continue; }
                var p = new Vector2(n.x, n.z) * Lato;
                float scala = Liscio(0f, 50f, fuori(p));        // 0 nel paese (misure vere), 1 fuori
                float altro = n.spiaggia - n.altro;             // positivo: qui comanda uno scoglio o una banchina

                // Nelle insenature vale la distanza ammorbidita (la sabbia riempie gli angoli), attorno alle punte quella vera (che gira
                // già tonda). Fuori dai paesi la riva sta una quindicina di metri più in là: copre gli spigoli della costa in scala.
                float onda = (Riva.Rumore(p / 38f + new Vector2(3f, 71f)) - 0.5f) * 7f + (Riva.Rumore(p / 13f + new Vector2(27f, 5f)) - 0.5f) * 2.2f;
                n.giu = Mathf.Min(n.d, liscia[i]) - Mathf.Lerp(-0.5f, 9f, scala) + onda * Mathf.Lerp(0.2f, 1f, scala);

                float largo = Mathf.Lerp(15f, 38f, Mathf.SmoothStep(0f, 1f, Riva.Rumore(p / 130f + new Vector2(11f, 90f)))) + 7f * (Riva.Rumore(p / 17f) - 0.5f);
                n.w = Mathf.Lerp(9f, largo, scala) + n.d;
                float terreno = Rilievo.QuotaBassa(p.x, p.y);
                if (n.d < 0f)
                {
                    n.w = Mathf.Min(n.w, 5f - altro * 0.8f);
                    if (scala > 0f)
                    {
                        n.w = Mathf.Min(n.w, (3f - terreno) * 6f);          // non si arrampica sulle colline
                        long blocco = Chiave(Mathf.FloorToInt(p.x / 40f), Mathf.FloorToInt(p.y / 40f));
                        if (!vicinoStrada.TryGetValue(blocco, out bool v)) vicinoStrada[blocco] = v = strada(p) < 100f;
                        if (v) n.w = Mathf.Min(n.w, strada(p) - 6f);
                        if (occupato(p)) n.w = -5f;
                    }
                    // ma vicino alla riva la terra finisce (Riva.Rientro) e sotto non c'è niente: lì la sabbia deve arrivare a filo, non sotto
                    n.w = Mathf.Max(n.w, 5.5f * Liscio(-9f, -4f, n.d) * (1f - Liscio(1f, 7f, altro)));
                }

                // le dune: una fila di gobbe larga una decina di metri dietro la spiaggia, dove c'è posto
                float fila = Liscio(1f, 7f, n.w) * (1f - Liscio(9f, 18f, n.w)) * Liscio(17f, 26f, largo) * scala * (n.d < 0f ? 1f : 0f);
                float gobbe = Riva.Rumore(p / 34f + new Vector2(50f, 8f));
                float duna = fila * (0.25f + 1.9f * gobbe * gobbe) * (0.55f + 0.9f * Riva.Rumore(p / 10f + new Vector2(4f, 44f)));
                n.erba = n.d < 0f ? (1f - Liscio(8f, 16f, n.w)) * scala : 0f;

                float giu = n.giu, k = Liscio(0f, 5f, n.w);
                float suolo = terreno * Mathf.Clamp01(1f - giu / 6f);
                float sopra = Discesa(giu) + Mathf.Lerp(0.03f, 0.08f, scala) * Mathf.Clamp01(1f - giu / 3f)
                    + 0.55f * (Riva.Rumore(p / 21f + new Vector2(80f, 13f)) - 0.5f) * Liscio(9f, 20f, giu);       // secche e canali
                n.y = n.d < 0f ? suolo + Mathf.Lerp(-0.25f, sopra + duna, k) : Mathf.Lerp(suolo + sopra, Sotto, Mathf.Max(Liscio(0f, 16f, altro), n.scavo * Liscio(0f, 3f, n.d)));
                n.sabbia = n.d >= 0f || (scala < 1f && sabbiosa(p)) ? 1f : Liscio(2.5f, 9f, n.w);
            }

            // la superficie
            var vert = new int[s_n];
            int Vertice(int i)
            {
                if (vert[i] > 0) return vert[i] - 1;
                var n = s_nodi[i];
                float x = n.x * Lato, z = n.z * Lato;
                Vector3 su = Rilievo.Normale(x, z);
                int e = Indice(n.x + 1, n.z), o = Indice(n.x - 1, n.z), a = Indice(n.x, n.z + 1), b = Indice(n.x, n.z - 1);
                if (e >= 0 && o >= 0 && a >= 0 && b >= 0)
                    su = Vector3.Lerp(su, new Vector3(s_nodi[o].y - s_nodi[e].y, 2f * Lato, s_nodi[b].y - s_nodi[a].y).normalized, n.d < 0f ? Liscio(1f, 7f, n.w) : 1f).normalized;
                terra.vertices.Add(new Vector3(x, n.y, z));
                terra.normals.Add(su);
                terra.uvs.Add(new Vector2(n.sabbia, n.erba));
                vert[i] = terra.vertices.Count;
                return vert[i] - 1;
            }
            bool Nascosto(int i) => s_nodi[i].d < 0f ? s_nodi[i].w <= 0f : s_nodi[i].y < -3.02f;
            for (int i = 0; i < s_n; i++)
            {
                int se = Indice(s_nodi[i].x + 1, s_nodi[i].z), no = Indice(s_nodi[i].x, s_nodi[i].z + 1), ne = Indice(s_nodi[i].x + 1, s_nodi[i].z + 1);
                if (se < 0 || no < 0 || ne < 0 || (Nascosto(i) && Nascosto(se) && Nascosto(no) && Nascosto(ne))) continue;
                int va = Vertice(i), vb = Vertice(no), vc = Vertice(ne), vd = Vertice(se);
                terra.triangles.Add(va); terra.triangles.Add(vb); terra.triangles.Add(vc);
                terra.triangles.Add(va); terra.triangles.Add(vc); terra.triangles.Add(vd);
            }

            // la schiuma: gli stessi quadretti a pelo d'acqua; la uv.y dice quanto si è lontani dalla riva
            if (schiuma == null) return;
            float V(int i) => (s_nodi[i].giu - Orlo + 0.7f) / 9f;
            var bolle = new int[s_n];
            int Bolla(int i)
            {
                if (bolle[i] > 0) return bolle[i] - 1;
                float x = s_nodi[i].x * Lato, z = s_nodi[i].z * Lato;
                schiuma.vertices.Add(new Vector3(x, Acqua + 0.02f, z));
                schiuma.normals.Add(Vector3.up);
                schiuma.uvs.Add(new Vector2((x + z) * 0.7f, V(i)));
                bolle[i] = schiuma.vertices.Count;
                return bolle[i] - 1;
            }
            for (int i = 0; i < s_n; i++)
            {
                if (s_nodi[i].d < -Dentro || s_nodi[i].spiaggia - s_nodi[i].altro > 7f) continue;
                int se = Indice(s_nodi[i].x + 1, s_nodi[i].z), no = Indice(s_nodi[i].x, s_nodi[i].z + 1), ne = Indice(s_nodi[i].x + 1, s_nodi[i].z + 1);
                if (se < 0 || no < 0 || ne < 0) continue;
                float a = V(i), b = V(se), c = V(no), e = V(ne);
                if (Mathf.Min(Mathf.Min(a, b), Mathf.Min(c, e)) > 1f || Mathf.Max(Mathf.Max(a, b), Mathf.Max(c, e)) < -0.1f) continue;
                int va = Bolla(i), vb = Bolla(no), vc = Bolla(ne), vd = Bolla(se);
                schiuma.triangles.Add(va); schiuma.triangles.Add(vb); schiuma.triangles.Add(vc);
                schiuma.triangles.Add(va); schiuma.triangles.Add(vc); schiuma.triangles.Add(vd);
            }
        }

        /// <summary>Segna sui nodi attorno la distanza da un lato della costa. Solo le spiagge creano nodi.</summary>
        static void Segna(Vector2 a, Vector2 b, bool spiaggia)
        {
            Vector2 lungo = b - a;
            float l2 = lungo.sqrMagnitude;
            if (l2 < 1e-6f) return;
            Vector2 destra = new Vector2(lungo.y, -lungo.x) / Mathf.Sqrt(l2);
            int x0 = Mathf.CeilToInt((Mathf.Min(a.x, b.x) - Raggio) / Lato), x1 = Mathf.FloorToInt((Mathf.Max(a.x, b.x) + Raggio) / Lato);
            int z0 = Mathf.CeilToInt((Mathf.Min(a.y, b.y) - Raggio) / Lato), z1 = Mathf.FloorToInt((Mathf.Max(a.y, b.y) + Raggio) / Lato);
            if (x1 - x0 > 400 || z1 - z0 > 400) return;         // il bordo della mappa: chilometri di linea dritta, lontano da tutto
            for (int z = z0; z <= z1; z++)
                for (int x = x0; x <= x1; x++)
                {
                    var p = new Vector2(x * Lato, z * Lato);
                    Vector2 q = p - (a + lungo * Mathf.Clamp01(Vector2.Dot(p - a, lungo) / l2));
                    float m = q.magnitude;
                    if (m > Raggio) continue;
                    long k = Chiave(x, z);
                    if (!s_dove.TryGetValue(k, out int i))
                    {
                        if (!spiaggia) continue;
                        if (s_n == s_nodi.Length) System.Array.Resize(ref s_nodi, s_n * 2);
                        s_dove[k] = i = s_n++;
                        s_nodi[i] = new Nodo { x = x, z = z, spiaggia = 1e3f, altro = 1e3f, vicino = 1e3f };
                    }
                    ref var n = ref s_nodi[i];
                    if (spiaggia) n.spiaggia = Mathf.Min(n.spiaggia, m); else n.altro = Mathf.Min(n.altro, m);
                    // terra o mare lo dice il lato più vicino; su un vertice, dove due lati sono pari, quello che il punto ha più di fronte
                    float fronte = Vector2.Dot(q, destra);
                    if (m < n.vicino - 1e-3f || (m < n.vicino + 1e-3f && Mathf.Abs(fronte) > Mathf.Abs(n.fronte))) { n.vicino = m; n.fronte = fronte; }
                }
        }

        /// <summary>Distanza dalla costa con segno, e la stessa sfumata su una decina di metri.</summary>
        static float[] Ammorbidisci()
        {
            var v = new float[s_n];
            var lati = new int[s_n * 4];
            for (int i = 0; i < s_n; i++)
            {
                ref var n = ref s_nodi[i];
                v[i] = n.d = n.fronte < 0f ? -n.vicino : n.vicino;
                lati[i * 4] = Indice(n.x + 1, n.z); lati[i * 4 + 1] = Indice(n.x - 1, n.z);
                lati[i * 4 + 2] = Indice(n.x, n.z + 1); lati[i * 4 + 3] = Indice(n.x, n.z - 1);
            }
            var w = new float[s_n];
            for (int giro = 0; giro < 9; giro++)
            {
                for (int i = 0; i < s_n; i++)
                {
                    int a = lati[i * 4], b = lati[i * 4 + 1], c = lati[i * 4 + 2], e = lati[i * 4 + 3];
                    w[i] = a < 0 || b < 0 || c < 0 || e < 0 ? v[i] : v[i] * 0.2f + (v[a] + v[b] + v[c] + v[e]) * 0.2f;
                }
                (v, w) = (w, v);
            }
            return v;
        }

        // ------------------------------------------------------------------ colore del mare

        static Texture2D s_basso;

        /// <summary>
        /// Passa allo shader del mare dove l'acqua è bassa: 1 a riva di una spiaggia, 0 un centinaio di metri più in là; davanti agli
        /// scogli un orlo chiaro più debole. Un byte ogni 16 metri.
        /// </summary>
        public static void AcquaBassa(List<Riva.Tratto> costa)
        {
            const float Cella = 16f, Largo = 125f, Scogli = 45f;
            Vector2 min = Vector2.one * 1e9f, max = Vector2.one * -1e9f;
            foreach (var t in costa) foreach (var p in t.punti) { min = Vector2.Min(min, p); max = Vector2.Max(max, p); }
            if (max.x < min.x) return;
            min -= Vector2.one * (Largo + Cella); max += Vector2.one * (Largo + Cella);
            int nx = Mathf.CeilToInt((max.x - min.x) / Cella), nz = Mathf.CeilToInt((max.y - min.y) / Cella);
            var v = new byte[nx * nz];
            foreach (var t in costa)
            {
                bool sabbia = t.tipo == Riva.Spiaggia;
                float raggio = sabbia ? Largo : Scogli;
                for (int i = 0; i + 1 < t.punti.Count; i++)
                {
                    Vector2 a = (t.punti[i] - min) / Cella, lungo = (t.punti[i + 1] - t.punti[i]) / Cella;
                    float l2 = Mathf.Max(lungo.sqrMagnitude, 1e-6f), r = raggio / Cella;
                    if (l2 > 1e4f) continue;            // il bordo della mappa
                    Vector2 b = a + lungo;
                    int x0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.x, b.x) - r)), x1 = Mathf.Min(nx - 1, Mathf.CeilToInt(Mathf.Max(a.x, b.x) + r));
                    int z0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.y, b.y) - r)), z1 = Mathf.Min(nz - 1, Mathf.CeilToInt(Mathf.Max(a.y, b.y) + r));
                    for (int z = z0; z <= z1; z++)
                        for (int x = x0; x <= x1; x++)
                        {
                            var p = new Vector2(x + 0.5f, z + 0.5f);        // il centro del texel
                            float d = (p - a - lungo * Mathf.Clamp01(Vector2.Dot(p - a, lungo) / l2)).magnitude * Cella;
                            float q = sabbia ? 1f - Mathf.Clamp01((d - 18f) / (Largo - 18f)) : 0.42f * (1f - Mathf.Clamp01(d / Scogli));
                            byte w = (byte)(q * 255f);
                            if (w > v[z * nx + x]) v[z * nx + x] = w;
                        }
                }
            }
            s_basso = new Texture2D(nx, nz, TextureFormat.R8, false, true) { name = "acqua_bassa", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            s_basso.LoadRawTextureData(v);
            s_basso.Apply(false, true);
            Shader.SetGlobalTexture("_SalentoBasso", s_basso);      // tenuta in s_basso: Resources.UnloadUnusedAssets butta le texture che conosce solo lo shader
            Shader.SetGlobalVector("_SalentoBassoRect", new Vector4(min.x, min.y, 1f / (nx * Cella), 1f / (nz * Cella)));
        }

        // ------------------------------------------------------------------ chi posa qualcosa

        /// <summary>La spiaggia in un punto.</summary>
        public struct Punto
        {
            /// <summary>Quota vera della sabbia.</summary>
            public float y;
            /// <summary>Metri dall'acqua: positivi all'asciutto, negativi in mare.</summary>
            public float acqua;
            /// <summary>Metri dal bordo interno della sabbia (dove cominciano campagna o paese).</summary>
            public float bordo;
            /// <summary>Quanto è duna con l'erba, 0-1.</summary>
            public float erba;
        }

        /// <summary>C'è sabbia (o fondale di spiaggia) in questo punto? Falso anche dove la sabbia è finita sotto il terreno.</summary>
        public static bool Leggi(float x, float z, out Punto p)
        {
            p = default;
            if (s_n == 0) return false;
            float gx = x / Lato, gz = z / Lato;
            int ix = Mathf.FloorToInt(gx), iz = Mathf.FloorToInt(gz);
            int so = Indice(ix, iz), se = Indice(ix + 1, iz), no = Indice(ix, iz + 1), ne = Indice(ix + 1, iz + 1);
            if (so < 0 || se < 0 || no < 0 || ne < 0) return false;
            float fx = gx - ix, fz = gz - iz;
            // le stesse due facce della superficie
            float ka = 1f - Mathf.Max(fx, fz), kc = Mathf.Min(fx, fz), kb = Mathf.Abs(fx - fz);
            Nodo a = s_nodi[so], b = s_nodi[fx >= fz ? se : no], c = s_nodi[ne];
            p.bordo = a.w * ka + b.w * kb + c.w * kc;
            p.y = a.y * ka + b.y * kb + c.y * kc;
            p.acqua = Orlo - (a.giu * ka + b.giu * kb + c.giu * kc);
            p.erba = a.erba * ka + b.erba * kb + c.erba * kc;
            return p.bordo > 1.5f && p.y > -3f;
        }

        /// <summary>Sabbia all'asciutto: niente alberi, muretti, vigne.</summary>
        public static bool Asciutta(float x, float z) => Leggi(x, z, out var p) && p.acqua > 0f;
        /// <summary>Qui una barca tocca il fondo (sabbia a meno di 80 cm d'acqua).</summary>
        public static bool Secca(float x, float z) => Leggi(x, z, out var p) && p.y > Acqua - 0.8f;
    }
}
