using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>Pianta della base (Resources/Salento/aeroporto.json, scritta da Tools/aeroporto.py): metri dal luogo, x est, y nord,
    /// angoli di Unity (0 = nord, in senso orario).</summary>
    [System.Serializable]
    public class AeroportoDati
    {
        [System.Serializable] public class Linea { public List<float> p = new List<float>(); public float w; public bool terra; }
        [System.Serializable] public class Edificio { public string t; public float h; public List<float> p = new List<float>(); }
        [System.Serializable] public class Modello { public string n; public float x, y, r, a, b, h; }
        [System.Serializable] public class Punto { public float x, y, r, h; }
        [System.Serializable] public class Cancello { public string nome; public float x, y, r, largo; }
        [System.Serializable] public class Pista { public List<float> a = new List<float>(), b = new List<float>(); public float largo, oltre; }

        public List<float> recinto = new List<float>(), lampioni = new List<float>(), alberi = new List<float>();
        public Pista pista = new Pista();
        public List<Linea> raccordi = new List<Linea>(), piazzali = new List<Linea>(), strade = new List<Linea>(), reti = new List<Linea>();
        public List<Cancello> cancelli = new List<Cancello>();
        public List<Edificio> edifici = new List<Edificio>();
        public List<Modello> modelli = new List<Modello>();
        public List<Punto> altane = new List<Punto>(), cartelli = new List<Punto>(), aerei = new List<Punto>(), posti = new List<Punto>(), fari = new List<Punto>();
    }

    /// <summary>
    /// L'aeroporto militare di Galatina, in grandezza naturale: pista 14/32, raccordi, piazzali, hangar, caserme, rete e cancelli.
    /// La pianta sta nei dati; i modelli (aer_*) li fa Tools/modelli/aeroporto.py. Il terreno sotto lo spiana Tools/genera_rilievo.py.
    /// I soldati stanno in Core/ZonaMilitare.cs, i jet in Core/Aereo.cs.
    /// </summary>
    public static class Aeroporto
    {
        const string Luci = "aeroporto";      // nome con cui i lampioni della base stanno in Lampioni
        const float AltaRete = 2.5f;
        // il suolo è fatto di strati a pochi centimetri l'uno dall'altro, come le strade del resto della mappa
        const float YPrato = 0.02f, YPiazzale = 0.032f, YStrada = 0.04f, YRaccordo = 0.044f, YPista = 0.052f, YVernice = 0.066f;

        public static AeroportoDati Dati { get; private set; }
        /// <summary>Il luogo da cui partono le misure, a terra.</summary>
        public static Vector3 Centro { get; private set; }
        /// <summary>Il giro della rete, in coordinate di gioco (x, z).</summary>
        public static readonly List<Vector2> Recinto = new List<Vector2>();
        static Rect s_riquadro;

        /// <summary>Un punto della pianta in coordinate di gioco, alla quota del terreno.</summary>
        public static Vector3 InGioco(float x, float y, float sopra = 0f) => Rilievo.A(new Vector3(Centro.x + x, 0f, Centro.z + y)) + Vector3.up * sopra;

        /// <summary>Il punto è dentro la rete?</summary>
        public static bool Dentro(Vector3 p)
        {
            var q = new Vector2(p.x, p.z);
            return Recinto.Count > 2 && s_riquadro.Contains(q) && PolygonUtil.Contains(Recinto, q);
        }

        /// <summary>Metri dalla rete, dentro o fuori (infinito se la base non c'è).</summary>
        public static float DistanzaRete(Vector3 p)
        {
            if (Recinto.Count < 3) return float.MaxValue;
            var q = new Vector2(p.x, p.z);
            return (PolygonUtil.ClosestPointOnPolygonEdge(Recinto, q, out _) - q).magnitude;
        }

        static Vector3 s_o;      // il luogo "in piano": i costruttori lavorano a quota 0 e il rilievo alza tutto
        static Vector3 P(float x, float y) => new Vector3(s_o.x + x, 0f, s_o.z + y);
        static List<Vector3> Punti(List<float> p)
        {
            var l = new List<Vector3>(p.Count / 2);
            for (int i = 0; i + 1 < p.Count; i += 2) l.Add(P(p[i], p[i + 1]));
            return l;
        }
        static List<Vector2> Piante(List<float> p)
        {
            var l = new List<Vector2>(p.Count / 2);
            for (int i = 0; i + 1 < p.Count; i += 2) l.Add(new Vector2(s_o.x + p[i], s_o.z + p[i + 1]));
            return l;
        }

        public static void Costruisci(SalentoWorld world, Vector3 luogo, MeshBatcher solid, MeshBatcher deco, SalentoMaterials m)
        {
            Dati = null;
            Recinto.Clear();
            var ta = Resources.Load<TextAsset>("Salento/aeroporto");
            if (ta == null) return;
            var d = Dati = JsonUtility.FromJson<AeroportoDati>(ta.text);
            s_o = new Vector3(luogo.x, 0f, luogo.z);
            Centro = Rilievo.A(s_o);
            Recinto.AddRange(Piante(d.recinto));
            s_riquadro = new Rect(Recinto[0], Vector2.zero);
            foreach (var q in Recinto) s_riquadro = Rect.MinMaxRect(Mathf.Min(s_riquadro.xMin, q.x), Mathf.Min(s_riquadro.yMin, q.y), Mathf.Max(s_riquadro.xMax, q.x), Mathf.Max(s_riquadro.yMax, q.y));

            // "deco" è lo strato dei dettagli, che sparisce a 320 m: pista e hangar si devono vedere dall'alto, quindi hanno il loro
            var suolo = new MeshBatcher(world.BuildParent, "Aeroporto", false);
            Vector3 lungo = (P(d.pista.b[0], d.pista.b[1]) - P(d.pista.a[0], d.pista.a[1])).normalized;
            Suolo(d, suolo, m, lungo);
            Pista(d, suolo, m, lungo);

            var nav = new Dictionary<Vector2Int, MeshBuilder>();
            MeshBatcher.Ancora(Centro.y);      // la base è in piano: edifici e modelli stanno rigidi a una quota sola
            foreach (var e in d.edifici) Edificio(e, solid, suolo, deco, m, nav);
            var lib = OsmTownBuilder.Lib(m);
            foreach (var q in d.modelli) Modello(lib, q.n, P(q.x, q.y), q.r, solid, suolo, deco, nav);
            foreach (var q in d.altane) Modello(lib, "aer_altana", P(q.x, q.y), q.r, solid, suolo, deco, nav);
            foreach (var q in d.fari) Modello(lib, "aer_faro", P(q.x, q.y), q.r, solid, suolo, deco, nav);
            foreach (var q in d.cartelli) Modello(lib, "aer_cartello", P(q.x, q.y), q.r, solid, suolo, deco, nav);
            Reti(world, d, deco, m, nav);
            MeshBatcher.FineAncora();

            Verde(d, lib);
            for (int i = 0; i + 1 < d.lampioni.Count; i += 2)
            {
                Vector3 p = P(d.lampioni[i], d.lampioni[i + 1]);
                lib.AddInstanced("lampione", p, 0f, Vector3.one, 320f);
                Lampioni.Add(Luci, p);
            }
            if (Application.isPlaying)
                foreach (var c in d.cancelli) Sbarre(world, lib, c);
            suolo.Flush();

            world.NavLuoghi.Clear();
            foreach (var mb in nav.Values)
            {
                if (mb.VertexCount == 0) continue;
                Rilievo.Posa(mb);
                world.NavLuoghi.Add(mb.ToMesh("NavMesh aeroporto"));
            }
        }

        // ------------------------------------------------------------------ suolo

        static Material Tex(SalentoMaterials m, string nome) => m.Get("prop_" + nome, Color.white, 0.1f, Resources.Load<Texture2D>("Salento/Textures/props/" + nome));

        /// <summary>Le texture di piazzali e pista seguono la direzione della pista: i giunti delle lastre sono paralleli agli hangar.</summary>
        static void Allinea(MeshBuilder mb, int da, Vector3 lungo, float metri)
        {
            Vector3 lato = Vector3.Cross(Vector3.up, lungo);
            for (int i = da; i < mb.vertices.Count; i++)
            {
                Vector3 q = mb.vertices[i] - s_o;
                mb.uvs[i] = new Vector2(Vector3.Dot(q, lato), Vector3.Dot(q, lungo)) / metri;
            }
        }

        static void Poligono(MeshBuilder mb, List<Vector2> pp, float y)
        {
            int o = mb.vertices.Count;
            foreach (var q in pp) { mb.vertices.Add(new Vector3(q.x, y, q.y)); mb.normals.Add(Vector3.up); mb.uvs.Add(q * 0.1f); }
            foreach (int i in PolygonUtil.Triangulate(pp)) mb.triangles.Add(o + i);
        }

        static void Suolo(AeroportoDati d, MeshBatcher suolo, SalentoMaterials m, Vector3 lungo)
        {
            // il prato è quello delle scarpate (Terreno.shader): erba secca e chiazze verdi che non si ripetono mai, nemmeno viste
            // dal jet. La u dice quanto è coperto d'erba: 2 = tutto
            var prato = suolo.Get(m.Scarpata);
            int primo = prato.vertices.Count;
            Poligono(prato, Recinto, YPrato);
            for (int i = primo; i < prato.vertices.Count; i++) prato.uvs[i] = new Vector2(2f, 0f);
            var cemento = suolo.Get(Tex(m, "aer_cemento"));
            int da = cemento.vertices.Count;
            foreach (var q in d.piazzali) Poligono(cemento, Piante(q.p), YPiazzale);
            Allinea(cemento, da, lungo, 10f);
            var asfalto = suolo.Get(Tex(m, "aer_pista"));
            var giallo = suolo.Get(m.RigaGialla);
            foreach (var q in d.raccordi)
            {
                var pts = Punti(q.p);
                asfalto.AddRibbon(pts, q.w, YRaccordo);
                giallo.AddRibbon(pts, 0.22f, YVernice);       // la riga da seguire col ruotino
            }
            foreach (var q in d.strade) suolo.Get(q.terra ? m.Sterrato : m.Asfalto).AddRibbon(Punti(q.p), q.w, YStrada);
        }

        /// <summary>Rettangolo steso a terra: di = verso di lettura, u di lato e v in avanti rispetto all'origine.</summary>
        static void Steso(MeshBuilder mb, Vector3 o, Vector3 di, float u0, float u1, float v0, float v1, float y)
        {
            Vector3 lato = Vector3.Cross(Vector3.up, di);
            Vector3 q = o + Vector3.up * y;
            mb.AddQuad(q + lato * u0 + di * v0, q + lato * u0 + di * v1, q + lato * u1 + di * v1, q + lato * u1 + di * v0, 0.1f);
        }

        static void Pista(AeroportoDati d, MeshBatcher suolo, SalentoMaterials m, Vector3 lungo)
        {
            Vector3 a = P(d.pista.a[0], d.pista.a[1]), b = P(d.pista.b[0], d.pista.b[1]);
            float L = (b - a).magnitude, mezza = d.pista.largo * 0.5f, oltre = d.pista.oltre;
            var asfalto = suolo.Get(Tex(m, "aer_pista"));
            int da = asfalto.vertices.Count;
            for (float v = -oltre; v < L + oltre - 1f; v += 100f) Steso(asfalto, a, lungo, -mezza, mezza, v, Mathf.Min(v + 100f, L + oltre), YPista);
            Allinea(asfalto, da, lungo, 10f);

            var bianco = suolo.Get(m.Get("vernice_pista", new Color(0.93f, 0.93f, 0.90f), 0.1f));
            var giallo = suolo.Get(m.RigaGialla);
            var gomma = suolo.Get(m.Get("gomma_pista", new Color(0.235f, 0.235f, 0.24f), 0.05f));
            const float Bordo = 22f;                  // la pista vera è larga 45 m: il resto sono le banchine
            for (float v = 0f; v < L - 1f; v += 100f)
                for (int s = -1; s <= 1; s += 2)
                    Steso(bianco, a, lungo, s * Bordo - 0.45f, s * Bordo + 0.45f, v, Mathf.Min(v + 100f, L), YVernice);
            for (float v = 130f; v + 30f < L - 100f; v += 50f) Steso(bianco, a, lungo, -0.45f, 0.45f, v, v + 30f, YVernice);
            var rng = new System.Random(1432);
            for (int capo = 0; capo < 2; capo++)
            {
                Vector3 o = capo == 0 ? a : b, di = capo == 0 ? lungo : -lungo;
                for (int s = -1; s <= 1; s += 2)
                {
                    for (int i = 0; i < 6; i++) Steso(bianco, o, di, s * (2.7f + i * 3.4f) - 0.9f, s * (2.7f + i * 3.4f) + 0.9f, 6f, 36f, YVernice);   // soglia
                    Steso(bianco, o, di, s * 13.5f - 4f, s * 13.5f + 4f, 300f, 345f, YVernice);                                                     // punto di mira
                    for (int i = 0; i < 3; i++) Steso(bianco, o, di, s * (10f + i * 3.6f) - 1f, s * (10f + i * 3.6f) + 1f, 160f, 182f, YVernice);
                }
                int n = Mathf.RoundToInt(Mathf.Repeat(Mathf.Atan2(di.x, di.z) * Mathf.Rad2Deg - 3f, 360f) / 10f);    // meno la declinazione magnetica: 14 e 32
                Numero(bianco, o + di * 48f, di, n);
                // strisciate di gomma dove si tocca terra
                for (int i = 0; i < 26; i++)
                {
                    float u = (rng.Next(2) == 0 ? -1f : 1f) * (1.3f + (float)rng.NextDouble() * 3.2f), v = 190f + (float)rng.NextDouble() * 330f;
                    Steso(gomma, o, di, u - 0.16f, u + 0.16f, v, v + 30f + (float)rng.NextDouble() * 70f, YVernice - 0.006f);
                }
                // zona d'arresto: frecce gialle
                for (float v = 12f; v < oltre - 8f; v += 24f)
                    for (int s = -1; s <= 1; s += 2)
                    {
                        Vector3 lato = Vector3.Cross(Vector3.up, di) * s, punta = o - di * v + Vector3.up * YVernice, fine = punta + lato * 20f - di * 20f;
                        Vector3 larga = di * 1.3f;
                        if (s > 0) giallo.AddQuad(punta - larga, punta, fine, fine - larga); else giallo.AddQuad(punta, punta - larga, fine - larga, fine);
                    }
            }
            // luci di bordo pista, una ogni 60 m
            for (float v = 0f; v <= L; v += 60f)
                for (int s = -1; s <= 1; s += 2)
                {
                    Vector3 p = a + lungo * v + Vector3.Cross(Vector3.up, lungo) * (s * (mezza + 1.2f));
                    suolo.Get(m.Lanterna).AddBox(p, new Vector3(0.24f, 0.32f, 0.24f), 0f);
                    Lampioni.AddTesta(Luci, p + Vector3.up * 0.45f);
                }
        }

        // segmenti come quelli di una sveglia: a in alto, b e c a destra, d in basso, e e f a sinistra, g in mezzo
        static readonly string[] s_cifre = { "abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg", "abcdfg" };

        /// <summary>Il numero della pista, alto 18 m, che si legge arrivando nel verso di.</summary>
        static void Numero(MeshBuilder mb, Vector3 o, Vector3 di, int numero)
        {
            const float W = 6f, H = 18f, T = 1.6f, Passo = 10f;
            for (int k = 0; k < 2; k++)
            {
                float u = (k - 0.5f) * Passo;
                foreach (char c in s_cifre[k == 0 ? numero / 10 % 10 : numero % 10])
                    switch (c)
                    {
                        case 'a': Steso(mb, o, di, u - W / 2, u + W / 2, H - T, H, YVernice); break;
                        case 'g': Steso(mb, o, di, u - W / 2, u + W / 2, (H - T) / 2, (H + T) / 2, YVernice); break;
                        case 'd': Steso(mb, o, di, u - W / 2, u + W / 2, 0f, T, YVernice); break;
                        case 'b': Steso(mb, o, di, u + W / 2 - T, u + W / 2, H / 2, H, YVernice); break;
                        case 'c': Steso(mb, o, di, u + W / 2 - T, u + W / 2, 0f, H / 2, YVernice); break;
                        case 'e': Steso(mb, o, di, u - W / 2, u - W / 2 + T, 0f, H / 2, YVernice); break;
                        case 'f': Steso(mb, o, di, u - W / 2, u - W / 2 + T, H / 2, H, YVernice); break;
                    }
            }
        }

        // ------------------------------------------------------------------ edifici

        static MeshBuilder Nav(Dictionary<Vector2Int, MeshBuilder> nav, Vector3 p)
        {
            var k = new Vector2Int(Mathf.FloorToInt(p.x / 240f), Mathf.FloorToInt(p.z / 240f));
            if (!nav.TryGetValue(k, out var mb)) nav[k] = mb = new MeshBuilder();
            return mb;
        }

        static void Edificio(AeroportoDati.Edificio e, MeshBatcher solid, MeshBatcher suolo, MeshBatcher deco, SalentoMaterials m, Dictionary<Vector2Int, MeshBuilder> nav)
        {
            var pp = Piante(e.p);
            if (pp.Count < 3) return;
            if (PolygonUtil.SignedArea(pp) < 0f) pp.Reverse();       // antiorario: il fuori è a destra di ogni lato
            int n = pp.Count;
            float h = e.h;
            bool casa = e.t == "casa", lamiera = e.t == "capannone";
            int piani = Mathf.Max(1, Mathf.RoundToInt(h / 3.3f));

            if (e.t == "tettoia")
            {
                Poligono(solid.Get(Tex(m, "aer_lamiera")), pp, h);
                Sotto(suolo.Get(Tex(m, "aer_lamiera")), pp, h - 0.02f);
                var pali = solid.Get(m.Zincato);
                for (int i = 0; i < n; i++)
                {
                    Vector2 a = pp[i], b = pp[(i + 1) % n];
                    int k = Mathf.Max(1, Mathf.RoundToInt((b - a).magnitude / 6f));
                    for (int j = 0; j < k; j++)
                    {
                        Vector2 q = Vector2.Lerp(a, b, j / (float)k);
                        pali.AddBox(new Vector3(q.x, 0f, q.y), new Vector3(0.12f, h, 0.12f), 0f);
                    }
                    Orlo(suolo.Get(m.Zincato), a, b, h - 0.12f, 0.2f, 0.12f);
                }
                return;
            }

            var muro = solid.Get(casa ? Tex(m, "aer_caserma") : lamiera ? Tex(m, "aer_lamiera") : m.Panna);
            int lungo = 0;
            for (int i = 0; i < n; i++)
            {
                Vector2 a = pp[i], b = pp[(i + 1) % n];
                float L = (b - a).magnitude;
                if (L > (pp[(lungo + 1) % n] - pp[lungo]).magnitude) lungo = i;
                Vector3 A = new Vector3(a.x, 0f, a.y), B = new Vector3(b.x, 0f, b.y);
                if (!casa)
                {
                    Parete(muro, A, B, 0f, h, 0f, L * 0.5f, 0f, h * 0.5f);
                    continue;
                }
                // la texture ha due campate da 3,6 m: sotto il pianterreno con la porta, sopra il piano tipo
                int campate = Mathf.RoundToInt(L / 3.6f);
                float u = campate > 0 && L > 2.4f ? campate * 0.5f : 0.1f;
                float fase = i % 2 * 0.5f;                       // la porta non è sempre nello stesso posto
                for (int k = 0; k < piani; k++)
                    Parete(muro, A, B, h * k / piani, h * (k + 1) / piani, u > 0.1f ? fase : 0f, u > 0.1f ? fase + u : 0.1f, k == 0 ? 0f : 0.5f, k == 0 ? 0.5f : 1f);
                Orlo(suolo.Get(m.Cemento), a, b, h - 0.15f, 0.55f, 0.35f);
            }
            if (lamiera && n == 4) Falde(solid, muro, pp, h, m);
            else Poligono(solid.Get(casa || lamiera ? m.Guaina : m.Cemento), pp, h + (casa ? 0.1f : 0f));
            if (lamiera)
            {
                // portoni: uno a metà del lato più lungo; le rimesse lunghe ne hanno una fila, uno ogni 8 metri
                for (int i = 0; i < n; i++)
                {
                    Vector2 a = pp[i], b = pp[(i + 1) % n], v = (b - a).normalized, fuori = new Vector2(v.y, -v.x) * 0.05f;
                    float L = (b - a).magnitude;
                    if (i != lungo && L < 24f) continue;
                    int quanti = L < 24f ? 1 : Mathf.FloorToInt((L - 2f) / 8f);
                    float w = Mathf.Min(quanti > 1 ? 5f : 6f, L * 0.6f), alto = Mathf.Min(h * 0.8f, 5f);
                    for (int k = 0; k < quanti; k++)
                    {
                        Vector2 c = Vector2.Lerp(a, b, (k + 0.5f) / quanti) + fuori, p0 = c - v * w * 0.5f, p1 = c + v * w * 0.5f;
                        Parete(suolo.Get(Tex(m, "aer_portone")), new Vector3(p0.x, 0f, p0.y), new Vector3(p1.x, 0f, p1.y), 0f, alto, 0f, 1f, 0f, 1f);
                    }
                }
            }

            // per i soldati: una scatola alta quanto un piano
            var mb = Nav(nav, new Vector3(pp[0].x, 0f, pp[0].y));
            Poligono(mb, pp, 3f);
            for (int i = 0; i < n; i++)
            {
                Vector2 a = pp[i], b = pp[(i + 1) % n];
                Parete(mb, new Vector3(a.x, 0f, a.y), new Vector3(b.x, 0f, b.y), 0f, 3f, 0f, 1f, 0f, 1f);
            }
        }

        /// <summary>Parete da a a b (il fuori è alla destra di chi cammina da a a b), vista da fuori.</summary>
        static void Parete(MeshBuilder mb, Vector3 a, Vector3 b, float y0, float y1, float u0, float u1, float v0, float v1)
        {
            Vector3 g = Vector3.up * y0, s = Vector3.up * y1;
            mb.QuadUV(a + g, a + s, b + s, b + g, u0, u1, v0, v1);
        }

        /// <summary>Cornicione o bordo di gronda lungo un lato: sporge di 'largo' metri.</summary>
        static void Orlo(MeshBuilder mb, Vector2 a, Vector2 b, float y, float alto, float largo)
        {
            Vector2 d = b - a, c = (a + b) * 0.5f;
            mb.AddBox(new Vector3(c.x, y, c.y), new Vector3(largo, alto, d.magnitude + largo * 0.9f), Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg, true);
        }

        static void Sotto(MeshBuilder mb, List<Vector2> pp, float y)
        {
            int o = mb.vertices.Count;
            foreach (var q in pp) { mb.vertices.Add(new Vector3(q.x, y, q.y)); mb.normals.Add(Vector3.down); mb.uvs.Add(q * 0.5f); }
            var t = PolygonUtil.Triangulate(pp);
            for (int i = 0; i + 2 < t.Count; i += 3) { mb.triangles.Add(o + t[i]); mb.triangles.Add(o + t[i + 2]); mb.triangles.Add(o + t[i + 1]); }
        }

        /// <summary>Tetto a due falde su un capannone di quattro lati, col colmo lungo il lato maggiore.</summary>
        static void Falde(MeshBatcher solid, MeshBuilder muro, List<Vector2> pp, float h, SalentoMaterials m)
        {
            int k = (pp[1] - pp[0]).sqrMagnitude >= (pp[2] - pp[1]).sqrMagnitude ? 0 : 1;      // lato lungo: k → k+1
            Vector3 V(int i) { var q = pp[(i + k) % 4]; return new Vector3(q.x, h, q.y); }
            float alza = Mathf.Min((V(2) - V(1)).magnitude * 0.12f, 2.2f);
            Vector3 c0 = (V(0) + V(3)) * 0.5f + Vector3.up * alza, c1 = (V(1) + V(2)) * 0.5f + Vector3.up * alza;
            var tetto = solid.Get(m.Get("aer_tetto", new Color(0.80f, 0.84f, 0.83f), 0.15f, Resources.Load<Texture2D>("Salento/Textures/props/aer_lamiera")));
            tetto.AddQuad(V(0), c0, c1, V(1), 0.5f);
            tetto.AddQuad(V(2), c1, c0, V(3), 0.5f);
            // timpani, visti da fuori
            muro.AddTriangle(V(1), c1, V(2));
            muro.AddTriangle(V(3), c0, V(0));
        }

        static void Modello(PropLibrary lib, string nome, Vector3 p, float yaw, MeshBatcher solid, MeshBatcher suolo, MeshBatcher deco, Dictionary<Vector2Int, MeshBuilder> nav)
        {
            if (!lib.Has(nome)) return;
            bool piccolo = nome == "aer_cartello" || nome == "aer_jersey" || nome == "aer_camion";
            lib.Add(nome, solid, piccolo ? deco : suolo, p, yaw, 1f, fondi: true);
            Quaternion r = Quaternion.Euler(0f, yaw, 0f);
            foreach (var l in lib.Luci(nome)) Lampioni.AddTesta(Luci, p + r * l);
            var b = lib.Scatole(nome);
            for (int i = 0; b != null && i + 5 < b.Count; i += 6)
            {
                Vector3 c = p + r * new Vector3(b[i], 0f, b[i + 2]);
                Nav(nav, c).AddBox(c, new Vector3(b[i + 3], 3f, b[i + 5]), yaw);
            }
        }

        // ------------------------------------------------------------------ rete e cancelli

        static void Reti(SalentoWorld world, AeroportoDati d, MeshBatcher deco, SalentoMaterials m, Dictionary<Vector2Int, MeshBuilder> nav)
        {
            var maglia = deco.Get(m.Rete);
            var ferro = deco.Get(m.Zincato);
            var urti = new GameObject("Rete dell'aeroporto").transform;
            urti.SetParent(world.BuildParent, false);
            foreach (var giro in d.reti)
            {
                var pts = Punti(giro.p);
                for (int i = 0; i + 1 < pts.Count; i++)
                {
                    Vector3 a = pts[i], b = pts[i + 1], v = b - a;
                    float L = v.magnitude;
                    if (L < 0.05f) continue;
                    v /= L;
                    float yaw = Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg;
                    Vector3 su = Vector3.up * AltaRete;
                    maglia.QuadUV(a, a + su, b + su, b, 0f, L * 2f, 0f, AltaRete * 2f);
                    maglia.QuadUV(b, b + su, a + su, a, L * 2f, 0f, 0f, AltaRete * 2f);
                    int n = Mathf.Max(1, Mathf.RoundToInt(L / 3f));
                    for (int k = 0; k < n; k++) ferro.AddBox(a + v * (L * k / n), new Vector3(0.07f, AltaRete + 0.45f, 0.07f), yaw);
                    ferro.AddBox((a + b) * 0.5f + Vector3.up * (AltaRete - 0.03f), new Vector3(0.05f, 0.05f, L), yaw);
                    for (int k = 1; k <= 3; k++)                // tre giri di filo spinato
                        ferro.AddBox((a + b) * 0.5f + Vector3.up * (AltaRete + k * 0.14f), new Vector3(0.02f, 0.025f, L), yaw);

                    // ferma anche chi salta: più alta di quel che si scavalca, spessa abbastanza da reggere un'auto lanciata
                    var go = new GameObject("Tratto");
                    go.transform.SetParent(urti, false);
                    Vector3 c = (a + b) * 0.5f;
                    go.transform.SetPositionAndRotation(new Vector3(c.x, (Rilievo.Quota(a) + Rilievo.Quota(b)) * 0.5f + 1.6f, c.z), Quaternion.Euler(0f, yaw, 0f));
                    var box = go.AddComponent<BoxCollider>();
                    box.size = new Vector3(0.35f, 3.6f, L + 0.2f);
                    for (float t = 0f; t < L; t += 60f)          // un pezzo per riquadro: la NavMesh rilegge solo i vicini
                    {
                        float fine = Mathf.Min(t + 60f, L);
                        Vector3 q = a + v * ((t + fine) * 0.5f);
                        Nav(nav, q).AddBox(q, new Vector3(0.8f, 3f, fine - t + 0.3f), yaw);
                    }
                }
            }
        }

        static void Verde(AeroportoDati d, PropLibrary lib)
        {
            var pini = lib.Variants("pino_");
            var lecci = lib.Variants("leccio_");
            if (pini.Count == 0 || lecci.Count == 0) return;
            for (int i = 0; i + 1 < d.alberi.Count; i += 2)
            {
                int k = SalentoWorld.Hash("albero base " + i);
                var specie = k % 5 < 3 ? pini : lecci;
                float s = 0.75f + k / 7 % 40 * 0.01f;
                lib.AddInstanced(specie[k / 5 % specie.Count], P(d.alberi[i], d.alberi[i + 1]), k % 360, new Vector3(s, s, s), 600f);
            }
        }

        static void Sbarre(SalentoWorld world, PropLibrary lib, AeroportoDati.Cancello c)
        {
            Quaternion r = Quaternion.Euler(0f, c.r, 0f);      // z = fuori dalla base
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 p = InGioco(c.x, c.y) + r * new Vector3(s * (c.largo * 0.5f - 0.3f), 0f, -1.2f);
                var base_ = lib.CreaOggetto("aer_sbarra", world.BuildParent);
                if (base_ == null) return;
                base_.Value.oggetto.SetPositionAndRotation(p, r);
                Sbarra.Crea(lib, base_.Value.oggetto, p + Vector3.up * 0.98f, r * Quaternion.Euler(0f, s > 0 ? 180f : 0f, 0f), c.largo * 0.5f - 0.45f);
            }
        }
    }

    /// <summary>
    /// Il braccio della sbarra di un cancello: a piedi ferma (ma si scavalca), con un mezzo si sfonda e vola via.
    /// La rimettono a posto quando il giocatore è lontano.
    /// </summary>
    public class Sbarra : MonoBehaviour
    {
        Transform m_braccio;
        BoxCollider m_muro;
        bool m_rotta;

        public static void Crea(PropLibrary lib, Transform padre, Vector3 p, Quaternion r, float lunga)
        {
            var go = new GameObject("Braccio");
            go.transform.SetParent(padre, true);
            go.transform.SetPositionAndRotation(p, r);
            var b = lib.CreaOggetto("aer_sbarra_braccio", go.transform);
            if (b == null) return;
            var s = go.AddComponent<Sbarra>();
            s.m_braccio = b.Value.oggetto;
            s.m_braccio.localScale = new Vector3(lunga / 5.9f, 1f, 1f);
            s.m_muro = go.AddComponent<BoxCollider>();
            s.m_muro.center = new Vector3(lunga * 0.5f, 0f, 0f);
            s.m_muro.size = new Vector3(lunga, 0.16f, 0.12f);
            // il mezzo si sente due metri prima: così passa senza picchiare contro un muro finto
            var arrivo = go.AddComponent<BoxCollider>();
            arrivo.isTrigger = true;
            arrivo.center = new Vector3(lunga * 0.5f, 0f, 0f);
            arrivo.size = new Vector3(lunga, 1.4f, 4f);
            s.InvokeRepeating(nameof(Aggiusta), 5f, 5f);
        }

        void OnTriggerStay(Collider c)
        {
            if (m_rotta || c.attachedRigidbody == null) return;
            Vector3 v = c.attachedRigidbody.linearVelocity;
            var aereo = c.GetComponentInParent<Aereo>();
            if (aereo != null) v = aereo.Velocita;
            if (v.sqrMagnitude < 4f || (aereo == null && c.GetComponentInParent<Car>() == null)) return;
            Spezza(v);
        }

        /// <summary>Il braccio salta via nel verso di v (un mezzo che passa, un colpo di cannone).</summary>
        public void Spezza(Vector3 v)
        {
            if (m_rotta) return;
            m_rotta = true;
            m_muro.enabled = false;
            var volo = Instantiate(m_braccio.gameObject, m_braccio.position, m_braccio.rotation);
            volo.transform.localScale = m_braccio.lossyScale;
            m_braccio.gameObject.SetActive(false);
            var rb = volo.AddComponent<Rigidbody>();
            rb.mass = 12f;
            rb.linearVelocity = v * 0.8f + Vector3.up * 4f;
            rb.angularVelocity = Vector3.up * Random.Range(-6f, 6f);   // gira di piatto: capriolando la punta (6 m dal perno) passerebbe sotto l'asfalto
            Destroy(volo, 8f);
            StartCoroutine(Posa(rb));
            SalentoAudio.PlayCrash(transform.position, 0.5f);
        }

        /// <summary>Il braccio che vola non ha collider (il mezzo che lo sfonda ci picchierebbe contro): senza questo
        /// attraverserebbe l'asfalto. Quando tocca terra si ferma lì, steso, finché non sparisce.</summary>
        System.Collections.IEnumerator Posa(Rigidbody rb)
        {
            while (rb != null)
            {
                Vector3 p = rb.position;
                float terra = Rilievo.Quota(p) + 0.05f;
                if (p.y <= terra && rb.linearVelocity.y <= 0f)
                {
                    rb.isKinematic = true;
                    Vector3 asse = rb.rotation * Vector3.right;   // steso dalla parte dove punta davvero
                    asse.y = 0f;
                    rb.transform.SetPositionAndRotation(new Vector3(p.x, terra, p.z),
                        asse.sqrMagnitude > 0.001f ? Quaternion.FromToRotation(Vector3.right, asse.normalized) : Quaternion.identity);
                    yield break;
                }
                yield return null;
            }
        }

        void Aggiusta()
        {
            if (!m_rotta || Ped.Instance == null || (Ped.Instance.transform.position - transform.position).sqrMagnitude < 400f * 400f) return;
            m_rotta = false;
            m_muro.enabled = true;
            m_braccio.gameObject.SetActive(true);
        }
    }
}
