using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Il verde vero dentro un paese (Tools/natura_paesi.py): pineta, macchia, prato secco e roccia al posto del lastricato,
    /// con ogni albero dov'è davvero, i sentieri di terra e le scalinate. Serve dove il "centro" ha in mezzo una collina o un
    /// promontorio, come a Leuca fra il porto e il faro: senza, la pavimentazione del paese copriva anche il bosco.
    /// I colori del terreno li fa lo shader Salento/Terreno con la mappa data da <see cref="ImpostaMappa"/>; erba, cespugli e
    /// sassi attorno alla camera li mette DettagliCampagna.
    /// </summary>
    public sealed class Natura
    {
        /// <summary>Spiazzo pavimentato (un molo, un cortile grande): si lastrica anche dove il paese non arriva.</summary>
        const byte Spiazzo = 7;
        /// <summary>Molo di cemento: per il resto è paese (lampioni, niente verde), ma sopra non ci si stendono le chianche.</summary>
        const byte Molo = 8;
        /// <summary>Fondo di una cava di pietra leccese: roccia nuda e polvere bianca (Melpignano).</summary>
        const byte Cava = 9;
        const byte Libero = 0x80;       // quadretto con un sentiero o una scalinata: la classe resta, ma non ci cresce niente

        static readonly Dictionary<string, Natura> s_paesi = new Dictionary<string, Natura>();
        static Texture2D s_mappa;

        readonly byte[] m_classe;
        readonly int m_lato;
        readonly float m_cella, m_x0, m_z0;

        Natura(OsmNatura d, Vector2 centro)
        {
            m_lato = d.lato; m_cella = d.cella;
            m_x0 = centro.x - m_lato * m_cella * 0.5f; m_z0 = centro.y - m_lato * m_cella * 0.5f;
            m_classe = new byte[m_lato * m_lato];
            for (int i = 0, n = 0; i + 1 < d.tratti.Count; i += 2)
                for (int k = 0; k < d.tratti[i + 1] && n < m_classe.Length; k++) m_classe[n++] = (byte)d.tratti[i];
        }

        /// <summary>Il verde del paese che si sta costruendo; null se nei dati non c'è.</summary>
        internal static Natura Carica(string paese, OsmTownData d, Vector2 centro)
        {
            if (d.natura == null || d.natura.lato < 2) return null;
            var n = new Natura(d.natura, centro);
            foreach (var s in d.sentieri) n.Segna(s, centro);
            foreach (var t in Rilievo.Terrapieni) if (t.genere == Rilievo.Terrapieno.Viadotto) n.Spoglia(t);
            s_paesi[paese] = n;
            n.ImpostaMappa();
            DettagliCampagna.Rifai();
            return n;
        }

        /// <summary>Classe come in <see cref="Suolo"/> (Incolto, Pineta...); 0 = paese, o fuori dalla griglia.</summary>
        public int Classe(float x, float z) { int c = Leggi(x, z) & ~Libero; return c == Cava ? Suolo.Roccia : c >= Spiazzo ? 0 : c; }
        public int Classe(Vector3 p) => Classe(p.x, p.z);

        byte Leggi(float x, float z)
        {
            int c = Mathf.FloorToInt((x - m_x0) / m_cella), r = Mathf.FloorToInt((z - m_z0) / m_cella);
            return c >= 0 && r >= 0 && c < m_lato && r < m_lato ? m_classe[r * m_lato + c] : (byte)0;
        }

        /// <summary>Che cosa cresce in quel punto dentro un paese: 0 dove c'è il paese, un sentiero, la spiaggia, o il paese non ha questi dati.</summary>
        public static int NelPaese(float x, float z)
        {
            foreach (var n in s_paesi.Values)
            {
                byte v = n.Leggi(x, z);
                if (v != 0) return v < Spiazzo && v != Suolo.Spiaggia ? v : 0;
            }
            return 0;
        }

        /// <summary>In mezzo al verde o sul suo bordo: qui niente lampioni fitti, panchine e fioriere.</summary>
        public bool Attorno(Vector3 p, float r = 4.5f)
        {
            int n = 0;
            if (Classe(p.x - r, p.z) != 0) n++;
            if (Classe(p.x + r, p.z) != 0) n++;
            if (Classe(p.x, p.z - r) != 0) n++;
            if (Classe(p.x, p.z + r) != 0) n++;
            return n >= 2;
        }

        /// <summary>La linea passa per più di metà in mezzo al verde: è un sentiero, non un marciapiede.</summary>
        public bool Attraversa(List<Vector3> pts)
        {
            int si = 0, n = 0;
            for (int i = 0; i + 1 < pts.Count; i++)
            {
                int passi = Mathf.Max(1, Mathf.CeilToInt(Vector3.Distance(pts[i], pts[i + 1]) / 3f));
                for (int k = 0; k < passi; k++, n++) if (Attorno(Vector3.Lerp(pts[i], pts[i + 1], (k + 0.5f) / passi), 3f)) si++;
            }
            return si * 2 > n;
        }

        /// <summary>C'è verde, o uno spiazzo, nel rettangolo (con due quadretti di margine)?</summary>
        internal bool Tocca(float x0, float z0, float x1, float z1)
        {
            int c0 = Mathf.Max(0, Mathf.FloorToInt((x0 - m_x0) / m_cella) - 2), c1 = Mathf.Min(m_lato - 1, Mathf.FloorToInt((x1 - m_x0) / m_cella) + 2);
            int r0 = Mathf.Max(0, Mathf.FloorToInt((z0 - m_z0) / m_cella) - 2), r1 = Mathf.Min(m_lato - 1, Mathf.FloorToInt((z1 - m_z0) / m_cella) + 2);
            for (int r = r0; r <= r1; r++)
                for (int c = c0; c <= c1; c++) if (m_classe[r * m_lato + c] != 0) return true;
            return false;
        }

        /// <summary>Lastricato di una cella del paese (quadrata) che confina col verde: solo dove il verde non c'è. Il bordo è una
        /// linea curva e irregolare: quanto pavimento c'è attorno a ogni punto, più un po' di rumore, tagliato a metà.</summary>
        /// <param name="pavimento">il punto sta in una cella lastricata del paese?</param>
        internal void Lastrica(MeshBuilder mb, float x0, float z0, float lato, float y, float uv, Func<float, float, bool> pavimento)
        {
            const int Orlo = 2, Fitto = 2;        // quadretti guardati attorno alla cella; punti per quadretto
            const float Raggio = 1.5f;            // in quadretti
            int n = Mathf.RoundToInt(lato / m_cella), quanti = 0, tutto = (n + 2 * Orlo) * (n + 2 * Orlo);
            var pieno = new bool[n + 2 * Orlo, n + 2 * Orlo];
            for (int j = 0; j < n + 2 * Orlo; j++)
                for (int i = 0; i < n + 2 * Orlo; i++)
                {
                    float x = x0 + (i - Orlo + 0.5f) * m_cella, z = z0 + (j - Orlo + 0.5f) * m_cella;
                    int c = Leggi(x, z) & ~Libero;
                    if (pieno[i, j] = c == Spiazzo || (c == 0 && pavimento(x, z))) quanti++;
                }
            void Quadro(float xa, float xb, float za, float zb) => mb.QuadUV(new Vector3(xa, y, za), new Vector3(xa, y, zb), new Vector3(xb, y, zb), new Vector3(xb, y, za), xa * uv, xb * uv, za * uv, zb * uv);
            if (quanti == 0) return;
            if (quanti == tutto) { Quadro(x0, x0 + lato, z0, z0 + lato); return; }

            // sopra 0,5 è pavimento: conta solo la posizione, così due celle vicine combaciano
            int p = n * Fitto;
            float passo = m_cella / Fitto;
            var campo = new float[p + 1, p + 1];
            for (int v = 0; v <= p; v++)
                for (int u = 0; u <= p; u++)
                {
                    float a = (float)u / Fitto + Orlo, b = (float)v / Fitto + Orlo, somma = 0f, pesi = 0f;
                    for (int j = Mathf.CeilToInt(b - Raggio - 0.5f); j + 0.5f <= b + Raggio; j++)
                        for (int i = Mathf.CeilToInt(a - Raggio - 0.5f); i + 0.5f <= a + Raggio; i++)
                        {
                            float w = (1f - Mathf.Abs(i + 0.5f - a) / Raggio) * (1f - Mathf.Abs(j + 0.5f - b) / Raggio);
                            pesi += w;
                            if (pieno[i, j]) somma += w;
                        }
                    float rx = (x0 + u * passo) * 0.31f + 500f, rz = (z0 + v * passo) * 0.31f + 500f;
                    campo[u, v] = somma / pesi + (Mathf.PerlinNoise(rx, rz) - 0.5f) * 0.55f;
                }
            var giro = new List<Vector2>(8);
            for (int v = 0; v < p; v++)
                for (int u = 0; u < p; u++)
                {
                    int da = u;
                    while (u < p && campo[u, v] > 0.5f && campo[u + 1, v] > 0.5f && campo[u, v + 1] > 0.5f && campo[u + 1, v + 1] > 0.5f) u++;
                    if (u > da) Quadro(x0 + da * passo, x0 + u * passo, z0 + v * passo, z0 + (v + 1) * passo);
                    if (u >= p) break;
                    // quadretto di bordo: si tiene la parte sopra 0,5 (angoli in senso orario visti dall'alto: SO, NO, NE, SE)
                    giro.Clear();
                    for (int k = 0; k < 4; k++)
                    {
                        int ua = u + (k >> 1), va = v + ((k + 1 & 2) >> 1), ub = u + ((k + 1 & 3) >> 1), vb = v + ((k + 2 & 2) >> 1);
                        float fa = campo[ua, va] - 0.5f, fb = campo[ub, vb] - 0.5f;
                        var A = new Vector2(x0 + ua * passo, z0 + va * passo);
                        if (fa > 0f) giro.Add(A);
                        if (fa > 0f != fb > 0f) giro.Add(Vector2.Lerp(A, new Vector2(x0 + ub * passo, z0 + vb * passo), fa / (fa - fb)));
                    }
                    if (giro.Count < 3) continue;
                    int o = mb.vertices.Count;
                    foreach (var q in giro) { mb.vertices.Add(new Vector3(q.x, y, q.y)); mb.normals.Add(Vector3.up); mb.uvs.Add(q * uv); }
                    for (int k = 2; k < giro.Count; k++) { mb.triangles.Add(o); mb.triangles.Add(o + k - 1); mb.triangles.Add(o + k); }
                }
        }

        void Segna(OsmSentiero s, Vector2 centro)
        {
            for (int i = 0; i + 3 < s.points.Count; i += 2)
            {
                Vector2 a = centro + new Vector2(s.points[i], s.points[i + 1]), b = centro + new Vector2(s.points[i + 2], s.points[i + 3]);
                int passi = Mathf.CeilToInt((b - a).magnitude / 1.5f) + 1;
                float r = s.width * 0.5f + 0.4f;
                for (int k = 0; k <= passi; k++)
                    for (int q = 0; q < 5; q++)
                    {
                        Vector2 p = Vector2.Lerp(a, b, k / (float)passi) + (q == 0 ? Vector2.zero : new Vector2(q < 3 ? r : -r, q % 2 == 0 ? r : -r) * 0.7f);
                        int c = Mathf.FloorToInt((p.x - m_x0) / m_cella), g = Mathf.FloorToInt((p.y - m_z0) / m_cella);
                        if (c >= 0 && g >= 0 && c < m_lato && g < m_lato && m_classe[g * m_lato + c] != 0) m_classe[g * m_lato + c] |= Libero;
                    }
            }
        }

        /// <summary>Sul piano di un viadotto non cresce niente: erba e cespugli nascono alla quota più alta, cioè sull'asfalto.</summary>
        void Spoglia(Rilievo.Terrapieno t)
        {
            int c0 = Mathf.Max(0, Mathf.FloorToInt((t.riquadro.xMin - m_x0) / m_cella)), c1 = Mathf.Min(m_lato - 1, Mathf.FloorToInt((t.riquadro.xMax - m_x0) / m_cella));
            int r0 = Mathf.Max(0, Mathf.FloorToInt((t.riquadro.yMin - m_z0) / m_cella)), r1 = Mathf.Min(m_lato - 1, Mathf.FloorToInt((t.riquadro.yMax - m_z0) / m_cella));
            for (int r = r0; r <= r1; r++)
                for (int c = c0; c <= c1; c++)
                {
                    float x = m_x0 + (c + 0.5f) * m_cella, z = m_z0 + (r + 0.5f) * m_cella, h = m_cella * 0.5f;
                    if (m_classe[r * m_lato + c] != 0 && (t.Dentro(x, z) || t.Dentro(x - h, z - h) || t.Dentro(x + h, z - h) || t.Dentro(x - h, z + h) || t.Dentro(x + h, z + h)))
                        m_classe[r * m_lato + c] |= Libero;
                }
        }

        /// <summary>Un texel per quadretto: R incolto, G sottobosco, A roccia come la mappa di Suolo.cs; B = qui comanda questa mappa; R e A insieme = pietra bianca di cava.</summary>
        // ponytail: una mappa sola, quella dell'ultimo paese costruito; un atlante quando due paesi con questi dati si vedranno insieme
        void ImpostaMappa()
        {
            // attorno alle case e sotto le strade il terreno prende il colore di quello accanto, se no resta un alone di terra rossa
            const int Allarga = 5;
            var c = new byte[m_classe.Length];
            for (int i = 0; i < c.Length; i++) c[i] = (byte)(m_classe[i] & ~Libero);
            for (int giro = 0; giro < Allarga; giro++)
            {
                var prima = (byte[])c.Clone();
                for (int r = 1; r < m_lato - 1; r++)
                    for (int k = r * m_lato + 1; k < (r + 1) * m_lato - 1; k++)
                    {
                        if (prima[k] != 0) continue;
                        byte a = prima[k - 1], b = prima[k + 1], g = prima[k - m_lato], s = prima[k + m_lato];
                        c[k] = a != 0 ? a : b != 0 ? b : g != 0 ? g : s;
                    }
            }
            var px = new Color32[c.Length];
            for (int i = 0; i < px.Length; i++)
                switch (c[i])
                {
                    case Suolo.Coltura: px[i] = new Color32(0, 0, 255, 0); break;
                    case Suolo.Incolto: px[i] = new Color32(255, 0, 255, 0); break;
                    case Suolo.Pineta: px[i] = new Color32(0, 255, 255, 0); break;
                    case Suolo.Macchia: px[i] = new Color32(150, 105, 255, 0); break;
                    case Suolo.Roccia: case Spiazzo: px[i] = new Color32(0, 0, 255, 255); break;
                    case Cava: px[i] = new Color32(255, 0, 255, 255); break;
                }
            if (s_mappa != null) UnityEngine.Object.Destroy(s_mappa);
            s_mappa = new Texture2D(m_lato, m_lato, TextureFormat.RGBA32, false, true) { name = "mappa_natura", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            s_mappa.SetPixels32(px);
            s_mappa.Apply(false, true);
            float inverso = 1f / (m_lato * m_cella);
            Shader.SetGlobalTexture("_SalentoNatura", s_mappa);
            Shader.SetGlobalVector("_SalentoNaturaRect", new Vector4(m_x0, m_z0, inverso, inverso));
        }

        // ------------------------------------------------------------------ alberi

        /// <summary>Gli alberi veri, uno per uno. I pini grandi si vedono da lontano (dal porto si deve vedere la collina verde),
        /// gli altri solo da più vicino.</summary>
        internal IEnumerator Pianta(OsmTownData d, Vector2 centro, Func<Vector3, float, float, bool> libero, PropLibrary lib)
        {
            var pini = lib.Variants("pino_");
            var lecci = lib.Variants("leccio_");
            var ulivi = lib.Variants("ulivo_").FindAll(n => !n.Contains("secco"));
            if (pini.Count == 0 || lecci.Count == 0 || ulivi.Count == 0) yield break;
            var rng = new System.Random(4242);
            for (int i = 0, n = 0; i + 3 < d.piante.Count; i += 4, n++)
            {
                if ((n & 127) == 127) yield return null;
                var p = new Vector3(centro.x + d.piante[i + 1], 0f, centro.y + d.piante[i + 2]);
                float largo = d.piante[i + 3], r = (float)rng.NextDouble(), r2 = (float)rng.NextDouble(), giro = (float)rng.NextDouble() * 360f;
                if (!libero(p, 1f, 0.4f)) continue;
                if (d.piante[i] < 0.5f)
                {
                    float s = largo * 0.125f * (0.9f + r2 * 0.2f);       // la chioma del modello è larga una decina di metri
                    lib.AddInstanced(pini[rng.Next(pini.Count)], p, giro, new Vector3(s, s * (0.9f + r * 0.25f), s), r < 0.35f ? 900f : r2 < 0.5f ? 560f : 320f);
                }
                else if (d.piante[i] > 1.5f)
                    lib.AddInstanced(ulivi[rng.Next(ulivi.Count)], p, giro, Vector3.one * Mathf.Clamp(largo * 0.15f * (0.9f + r2 * 0.2f), 0.55f, 1.15f), 300f);
                else
                {
                    // lentischi e lecci bassi: larghi più che alti, con le foglie fino a terra
                    float s = largo * 0.165f * (0.9f + r2 * 0.2f), alto = s * (0.55f + r * 0.3f);
                    lib.AddInstanced(lecci[rng.Next(lecci.Count)], p + Vector3.down * (alto * 1.1f), giro, new Vector3(s, alto, s), largo > 4f ? 420f : 200f, largo > 4f);
                }
            }
        }

        // ------------------------------------------------------------------ sentieri e scalinate

        internal static IEnumerator Sentieri(OsmTownData d, Vector2 centro, MeshBatcher deco, MeshBatcher solid, SalentoMaterials mats, PropLibrary lib)
        {
            foreach (var s in d.sentieri)
            {
                if (s.modello) continue;
                var pts = new List<Vector3>();
                for (int i = 0; i + 1 < s.points.Count; i += 2) pts.Add(new Vector3(centro.x + s.points[i], 0f, centro.y + s.points[i + 1]));
                if (pts.Count < 2) continue;
                if (s.kind == "sentiero") deco.Get(mats.Sterrato).AddRibbon(pts, s.width, 0.03f);
                else if (s.kind == "cascata") Massi(pts, s.width, lib);
                else Scala(pts, s.width, s.kind == "scalinata", solid, mats);
                yield return null;
            }
        }

        /// <summary>Il punto (metri dal centro del paese) è su un sentiero o una scala, o appena accanto?</summary>
        internal static bool SuSentiero(OsmTownData d, float x, float y)
        {
            var p = new Vector2(x, y);
            foreach (var s in d.sentieri)
            {
                float m = s.width * 0.5f + 1.5f;
                for (int i = 0; i + 3 < s.points.Count; i += 2)
                    if ((PolygonUtil.ClosestPointOnSegment(new Vector2(s.points[i], s.points[i + 1]), new Vector2(s.points[i + 2], s.points[i + 3]), p) - p).sqrMagnitude < m * m) return true;
            }
            return false;
        }

        /// <summary>La scarpata di massi della cascata: file strette e sfalsate, ogni masso girato e grande a caso.</summary>
        static void Massi(List<Vector3> pts, float largo, PropLibrary lib)
        {
            var massi = lib.Variants("masso_");
            if (massi.Count == 0) return;
            var rng = new System.Random(77);
            Func<float> R = () => (float)rng.NextDouble();
            for (int i = 0; i + 1 < pts.Count; i++)
            {
                Vector3 d = pts[i + 1] - pts[i];
                float lungo = d.magnitude;
                d /= lungo;
                Vector3 lato = Vector3.Cross(Vector3.up, d);
                for (float s = 0.5f; s < lungo; s += 1.05f)
                    for (float o = -largo * 0.5f; o <= largo * 0.5f; o += 1.25f)
                    {
                        if (R() < 0.08f) continue;
                        Vector3 p = pts[i] + d * (s + (R() - 0.5f) * 1.1f) + lato * (o + (R() - 0.5f) * 1.2f);
                        float g = 0.55f + R() * R() * 0.85f;
                        p.y = g * (0.1f + R() * 0.25f);
                        lib.AddInstanced(massi[rng.Next(massi.Count)], Matrix4x4.TRS(p, Quaternion.Euler(R() * 50f - 25f, R() * 360f, R() * 50f - 25f),
                            new Vector3(g, g * (0.75f + R() * 0.5f), g * (0.8f + R() * 0.4f))), 420f, g > 0.8f);
                        if (g > 0.85f) DettagliCampagna.AddTronco(Rilievo.Su(p), g * 0.7f, g * 1.5f);
                    }
            }
        }

        /// <summary>
        /// Scalinata che segue il terreno: gradini veri, in piano, con i pianerottoli dove gira. Con i muri ai lati se è una
        /// scalinata monumentale. Tutto a quote assolute (MeshBatcher.Ancora), appena sopra il terreno.
        /// </summary>
        static void Scala(List<Vector3> pts, float largo, bool muri, MeshBatcher solid, SalentoMaterials mats)
        {
            const float Pedata = 0.32f, Alzata = 0.11f, Fondo = 40f;
            float m = largo * 0.5f;
            int n = pts.Count;
            var dir = new Vector3[n - 1];
            var inizio = new float[n];          // metri dall'inizio a ogni punto
            for (int i = 0; i < n - 1; i++)
            {
                dir[i] = pts[i + 1] - pts[i];
                float l = Mathf.Max(0.01f, dir[i].magnitude);
                dir[i] /= l;
                inizio[i + 1] = inizio[i] + l;
            }
            Vector3 P(int i, float s, float o) => pts[i] + dir[i] * (s - inizio[i]) + Vector3.Cross(Vector3.up, dir[i]) * o;
            float Terra(int i, float s)
            {
                float q = float.MinValue;
                for (int k = -1; k <= 1; k++) { Vector3 p = P(i, s, m * k); q = Mathf.Max(q, Rilievo.Quota(p.x, p.z)); }
                return q + 0.05f;
            }

            // pianerottoli: un quadrato in piano su ogni curva secca (e alle due punte un gradino solo)
            var piani = new List<(int i, float da, float a, float y)>();
            for (int i = 1; i < n - 1; i++)
            {
                if (Vector3.Dot(dir[i - 1], dir[i]) > 0.9f) continue;
                float y = float.MinValue;
                for (int k = -2; k <= 2; k++) y = Mathf.Max(y, Terra(k < 0 ? i - 1 : i, inizio[i] + k * m * 0.5f));
                piani.Add((i, inizio[i] - m, inizio[i] + m, y));
            }
            // quota della scala: il terreno, raccordato in pochi metri con i pianerottoli
            float Quota(int i, float s)
            {
                float y = Terra(i, s);
                float su = 0f;
                foreach (var q in piani)
                {
                    if (s >= q.da && s <= q.a) return q.y;
                    float d = s < q.da ? q.da - s : s - q.a;
                    if (d < 6f) su = Mathf.Max(su, (q.y - Terra(s < q.da ? q.i - 1 : q.i, s < q.da ? q.da : q.a)) * (1f - d / 6f));
                }
                return y + su;
            }

            float quota = float.MaxValue;
            for (int i = 0; i < n; i++) quota = Mathf.Min(quota, Rilievo.Quota(pts[i].x, pts[i].z));
            quota -= Fondo;                     // tutti i vertici ben sopra lo zero dell'ancora: restano rigidi
            MeshBatcher.Ancora(quota);
            var pietra = solid.Get(mats.PietraChiara);
            void Gradino(Vector3 c, float lungo, float y, float yaw)
                => pietra.AddBox(new Vector3(c.x, y - quota - 0.9f, c.z), new Vector3(largo, 0.9f, lungo), yaw);

            for (int i = 0; i < n - 1; i++)
            {
                float yaw = Mathf.Atan2(dir[i].x, dir[i].z) * Mathf.Rad2Deg;
                float da = inizio[i], a = inizio[i + 1];
                foreach (var q in piani) { if (q.i == i) da = q.a; if (q.i == i + 1) a = q.da; }
                float s0 = da, y0 = Quota(i, da + 0.01f);
                for (float s = da + Pedata; ; s += Pedata)
                {
                    bool fine = s >= a - 0.05f;
                    float y = fine ? y0 : Quota(i, s);
                    if (!fine && Mathf.Abs(y - y0) < Alzata) continue;
                    float s1 = fine ? a : s;
                    if (s1 - s0 > 0.02f) Gradino(P(i, (s0 + s1) * 0.5f, 0f), s1 - s0 + 0.01f, y0, yaw);
                    if (fine) break;
                    s0 = s; y0 = y;
                }
                foreach (var q in piani) if (q.i == i) Gradino(pts[i], largo, q.y, yaw);

                if (!muri) continue;
                // muri bassi di pietra ai due lati: seguono la pendenza, e si interrompono dove la scala gira
                for (int lato = -1; lato <= 1; lato += 2)
                {
                    int pezzi = Mathf.Max(1, Mathf.RoundToInt((inizio[i + 1] - inizio[i] + 2f * m) / 1.5f));
                    for (int k = 0; k < pezzi; k++)
                    {
                        float u = inizio[i] - m + (inizio[i + 1] - inizio[i] + 2f * m) * k / pezzi, v = inizio[i] - m + (inizio[i + 1] - inizio[i] + 2f * m) * (k + 1) / pezzi;
                        if ((i == 0 && v < inizio[0] + 0.1f) || (i == n - 2 && u > inizio[n - 1] - 0.1f)) continue;
                        Vector3 mezzo = P(i, (u + v) * 0.5f, lato * (m + 0.18f));
                        bool ingombra = false;
                        for (int j = 0; j < n - 1 && !ingombra; j++)
                            ingombra = j != i && (PolygonUtil.ClosestPointOnSegment(new Vector2(pts[j].x, pts[j].z), new Vector2(pts[j + 1].x, pts[j + 1].z), new Vector2(mezzo.x, mezzo.z))
                                - new Vector2(mezzo.x, mezzo.z)).magnitude < m + 0.05f;
                        if (ingombra) continue;
                        MuroInclinato(pietra, P(i, u, lato * m), P(i, v, lato * m), P(i, v, lato * (m + 0.36f)), P(i, u, lato * (m + 0.36f)),
                            Quota(i, Mathf.Clamp(u, inizio[i], inizio[i + 1])) - quota, Quota(i, Mathf.Clamp(v, inizio[i], inizio[i + 1])) - quota, 0.6f, 1.4f);
                    }
                }
            }
            MeshBatcher.FineAncora();
        }

        /// <summary>Un pezzo di muro con la cima in pendenza: base a-b-c-d (a e d a un capo, b e c all'altro), quote ai due capi.</summary>
        static void MuroInclinato(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d, float ya, float yb, float su, float giu)
        {
            Vector3 V(Vector3 p, float y) { p.y = y; return p; }
            void Q(Vector3 p, Vector3 q, Vector3 r, Vector3 s, Vector3 fuori)
            {
                if (Vector3.Dot(Vector3.Cross(q - p, r - p), fuori) < 0f) mb.AddQuad(p, s, r, q, 0.5f); else mb.AddQuad(p, q, r, s, 0.5f);
            }
            Vector3 asse = b - a, lato = d - a;
            Q(V(a, ya + su), V(b, yb + su), V(c, yb + su), V(d, ya + su), Vector3.up);
            Q(V(a, ya - giu), V(b, yb - giu), V(b, yb + su), V(a, ya + su), -lato);
            Q(V(d, ya - giu), V(c, yb - giu), V(c, yb + su), V(d, ya + su), lato);
            Q(V(a, ya - giu), V(a, ya + su), V(d, ya + su), V(d, ya - giu), -asse);
            Q(V(b, yb - giu), V(b, yb + su), V(c, yb + su), V(c, yb - giu), asse);
        }

        // ------------------------------------------------------------------ monumenti

        /// <summary>Monumento con la sua forma vera (statua, busto, stele, croce, colonna, scultura, targa): pietra semplice, stile PS2.
        /// Senza forma = stele. Ritorna false per obelisco e caduti: ci pensano i modelli.</summary>
        internal static bool Monumento(string forma, Vector3 p, float yaw, MeshBatcher solid, SalentoMaterials mats)
        {
            if (forma == "obelisco" || forma == "caduti") return false;
            MeshBatcher.Ancora(Rilievo.Quota(p.x, p.z));
            var pietra = solid.Get(mats.PietraLeccese);
            Quaternion q = Quaternion.Euler(0f, yaw, 0f);
            void TondoA(float x, float y, float z, float r, float h, float cima, int lati) => pietra.AddCylinder(p + q * new Vector3(x, 0f, z) + Vector3.up * y, r, h, lati, cima);
            void Blocco(float x, float y, float z, float l, float h, float w) => pietra.AddBox(p + q * new Vector3(x, 0f, z) + Vector3.up * y, new Vector3(l, h, w), yaw, y > 1.5f);
            void Tondo(float y, float r, float h, float cima, int lati = 10) => pietra.AddCylinder(p + Vector3.up * y, r, h, lati, cima);
            switch (forma)
            {
                case "targa":
                    Blocco(0f, -0.4f, 0f, 1.1f, 1.45f, 0.28f);
                    Blocco(0f, 1.05f, 0f, 1.2f, 0.08f, 0.36f);
                    break;
                case "croce":
                    for (int k = 0; k < 3; k++) Blocco(0f, k == 0 ? -0.5f : k * 0.22f, 0f, 2.6f - k * 0.7f, k == 0 ? 0.72f : 0.22f, 2.6f - k * 0.7f);
                    Blocco(0f, 0.66f, 0f, 0.62f, 0.9f, 0.62f);
                    Tondo(1.56f, 0.17f, 2.7f, 0.14f);
                    Tondo(4.26f, 0.16f, 0.22f, 0.28f);
                    Blocco(0f, 4.48f, 0f, 0.15f, 1.3f, 0.15f);
                    Blocco(0f, 5.18f, 0f, 0.82f, 0.16f, 0.15f);
                    break;
                case "colonna":
                    for (int k = 0; k < 2; k++) Blocco(0f, k == 0 ? -0.5f : 0.3f, 0f, 3.2f - k, k == 0 ? 0.8f : 0.35f, 3.2f - k);
                    Blocco(0f, 0.65f, 0f, 1.35f, 1.3f, 1.35f);
                    Tondo(1.95f, 0.62f, 0.25f, 0.5f, 14);
                    Tondo(2.2f, 0.46f, 6.6f, 0.38f, 14);
                    Tondo(8.8f, 0.38f, 0.45f, 0.72f, 14);
                    Blocco(0f, 9.25f, 0f, 1.25f, 0.18f, 1.25f);
                    break;
                case "scultura":
                    Blocco(0f, -0.4f, 0f, 1.8f, 0.75f, 1.4f);
                    Blocco(-0.45f, 0.35f, 0f, 0.42f, 2.3f, 0.5f);
                    Blocco(0.4f, 0.35f, 0.05f, 0.5f, 1.7f, 0.42f);
                    Blocco(-0.02f, 1.75f, 0f, 1.5f, 0.34f, 0.46f);
                    break;
                case "busto":
                    // spalle e testa su un cippo, come nei giardini pubblici
                    Blocco(0f, -0.4f, 0f, 0.74f, 0.55f, 0.74f);
                    Blocco(0f, 0.15f, 0f, 0.46f, 1.2f, 0.46f);
                    Blocco(0f, 1.35f, 0f, 0.56f, 0.08f, 0.56f);
                    Tondo(1.43f, 0.11f, 0.06f, 0.09f, 8);
                    Blocco(0f, 1.48f, 0f, 0.3f, 0.09f, 0.2f);      // petto che si allarga fino alle spalle
                    Blocco(0f, 1.56f, 0f, 0.42f, 0.09f, 0.23f);
                    Blocco(0f, 1.64f, 0f, 0.52f, 0.11f, 0.22f);
                    Blocco(0f, 1.74f, 0f, 0.36f, 0.05f, 0.18f);
                    Tondo(1.78f, 0.085f, 0.08f, 0.065f, 8);
                    TondoA(0f, 1.84f, 0.02f, 0.07f, 0.07f, 0.1f, 10);
                    TondoA(0f, 1.91f, 0.02f, 0.1f, 0.09f, 0.108f, 10);
                    TondoA(0f, 2f, 0.01f, 0.108f, 0.06f, 0.085f, 10);
                    TondoA(0f, 2.06f, 0.005f, 0.085f, 0.035f, 0.035f, 10);
                    Blocco(0f, 1.93f, 0.125f, 0.03f, 0.05f, 0.04f);   // naso
                    break;
                case "statua":
                    // statua: figura in piedi con il manto, sul piedistallo
                    Blocco(0f, -0.4f, 0f, 1.5f, 0.6f, 1.5f);
                    Blocco(0f, 0.2f, 0f, 1f, 1.35f, 1f);
                    Blocco(0f, 1.55f, 0f, 1.16f, 0.1f, 1.16f);
                    Tondo(1.65f, 0.36f, 1.05f, 0.24f);
                    Tondo(2.7f, 0.24f, 0.32f, 0.27f);
                    Tondo(3.02f, 0.27f, 0.14f, 0.09f);
                    Tondo(3.16f, 0.1f, 0.13f, 0.13f, 8);
                    Tondo(3.29f, 0.13f, 0.16f, 0.05f, 8);
                    Blocco(-0.27f, 2.2f, -0.1f, 0.13f, 0.75f, 0.17f);
                    Blocco(0.27f, 2.2f, -0.1f, 0.13f, 0.75f, 0.17f);
                    Blocco(0f, 2.2f, -0.24f, 0.5f, 0.15f, 0.15f);
                    break;
                default:
                    // stele: lastra alta su due gradini
                    Blocco(0f, -0.4f, 0f, 1.7f, 0.6f, 1.1f);
                    Blocco(0f, 0.2f, 0f, 1.25f, 0.25f, 0.7f);
                    Blocco(0f, 0.45f, 0f, 0.85f, 1.65f, 0.3f);
                    Blocco(0f, 2.1f, 0f, 0.95f, 0.12f, 0.4f);
                    break;
            }
            MeshBatcher.FineAncora();
            return true;
        }
    }
}
