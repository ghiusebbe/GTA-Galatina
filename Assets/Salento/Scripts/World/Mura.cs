using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Mura di una città (Gallipoli e Otranto vecchie): il muro a scarpa fra la parte bassa e quella alta, il cordone, il
    /// parapetto, le rampe che scendono, i ponti ad archi sul fossato e le porte. Giri e quote stanno in Rilievo.Terrapieni
    /// (Tools/terrapieni.py): a Gallipoli la città e la strada del ponte, a Otranto città, fossato, castello, torri e ponti.
    /// E il muro del lungomare delle marine (Santa Maria al Bagno), col muretto basso e le scalette che scendono agli scogli,
    /// e il canale di Torre San Giovanni coi suoi ponti piatti.
    /// Qui la geometria nasce già alla quota vera: i materiali Mura* li usa solo questa classe.
    /// </summary>
    public static class Mura
    {
        const float Parapetto = 1.0f, Spesso = 0.5f, Passo = 3f, MetriTex = 4f;

        struct Punto { public Vector2 p, n; public float s; }

        /// <summary>Gli strati del paese, in ordine di precedenza (lista vuota se non ha mura).</summary>
        public static List<Rilievo.Terrapieno> Di(Vector3 centro)
        {
            var esito = new List<Rilievo.Terrapieno>();
            foreach (var t in Rilievo.Terrapieni)
                if ((t.riquadro.center - new Vector2(centro.x, centro.z)).magnitude < 1100f) esito.Add(t);   // i viadotti di Otranto stanno sul bordo del paese
            return esito;
        }

        /// <summary>Il suolo degli strati fino al filo dei muri, già alla sua quota, compreso quello sotto i ponti.</summary>
        public static MeshBuilder Suolo(List<Rilievo.Terrapieno> strati)
        {
            var mb = Celle(strati);
            Rilievo.Posa(mb, true);
            Tieni(mb, strati, true);
            foreach (var t in strati)
                if (t.ponte && t.genere != Rilievo.Terrapieno.Viadotto && Fianchi(t, out var sin, out var des, out int sotto)) SuoloSotto(mb, sin, des, sotto, 0f, 1f, 0.3f);
            return mb;
        }

        /// <summary>Il terreno della valle sotto i viadotti: è terra come quella attorno, non il lastricato degli altri strati. Verso le
        /// testate, dove arriva a filo del piano, non serve.</summary>
        public static MeshBuilder SuoloViadotti(List<Rilievo.Terrapieno> strati)
        {
            var mb = new MeshBuilder();
            foreach (var t in strati)
            {
                if (t.genere != Rilievo.Terrapieno.Viadotto || !Fianchi(t, out var sin, out var des, out int sotto)) continue;
                int n = Mathf.Max(1, Mathf.CeilToInt((sin.a - sin.da).magnitude / 2f));
                bool Libero(int i)
                {
                    float giu = 0f;
                    for (int k = 0; k < 3; k++)
                    {
                        Vector2 p = Vector2.Lerp(Vector2.Lerp(sin.da, sin.a, i / (float)n), Vector2.Lerp(des.da, des.a, i / (float)n), k * 0.5f);
                        giu = Mathf.Max(giu, t.Quota(p.x, p.y) - Rilievo.QuotaStrato(p.x, p.y, sotto));
                    }
                    return giu > 0.15f;
                }
                for (int i = 0; i < n; i++)
                    if (Libero(i) || Libero(i + 1)) SuoloSotto(mb, sin, des, sotto, i / (float)n, (i + 1) / (float)n, 0.3f);
            }
            return mb;
        }

        /// <summary>La cella (colonna, riga) del rilievo tocca questo strato?</summary>
        public static bool Tocca(Rilievo.Terrapieno t, int ix, int iz)
        {
            float c = Rilievo.Cella, x = Rilievo.X0 + ix * c, z = Rilievo.Z0 + iz * c;
            return x < t.riquadro.xMax && x + c > t.riquadro.xMin && z < t.riquadro.yMax && z + c > t.riquadro.yMin;
        }

        /// <summary>Le celle del rilievo toccate dagli strati, in piano e una volta sola.</summary>
        public static MeshBuilder Celle(IReadOnlyList<Rilievo.Terrapieno> strati, System.Func<int, int, bool> scarta = null)
        {
            var mb = new MeshBuilder();
            float c = Rilievo.Cella;
            var fatte = new HashSet<Vector2Int>();
            foreach (var t in strati)
                for (int iz = Mathf.FloorToInt((t.riquadro.yMin - Rilievo.Z0) / c); Rilievo.Z0 + iz * c < t.riquadro.yMax; iz++)
                    for (int ix = Mathf.FloorToInt((t.riquadro.xMin - Rilievo.X0) / c); Rilievo.X0 + ix * c < t.riquadro.xMax; ix++)
                    {
                        if (!fatte.Add(new Vector2Int(ix, iz)) || (scarta != null && scarta(ix, iz))) continue;
                        float x = Rilievo.X0 + ix * c, z = Rilievo.Z0 + iz * c;
                        mb.AddQuad(new Vector3(x, 0.004f, z), new Vector3(x, 0.004f, z + c), new Vector3(x + c, 0.004f, z + c), new Vector3(x + c, 0.004f, z));
                    }
            return mb;
        }

        /// <summary>Tiene solo i triangoli dentro (o fuori da) tutti gli strati. Dopo Rilievo.Posa, che li ha già tagliati lungo i muri.</summary>
        public static void Tieni(MeshBuilder mb, List<Rilievo.Terrapieno> strati, bool dentro)
        {
            var tri = mb.triangles;
            int w = 0;
            for (int i = 0; i < tri.Count; i += 3)
            {
                Vector3 g = (mb.vertices[tri[i]] + mb.vertices[tri[i + 1]] + mb.vertices[tri[i + 2]]) / 3f;
                bool qui = false;
                foreach (var t in strati) if (t.Dentro(g.x, g.z)) { qui = true; break; }
                if (qui != dentro) continue;
                int a = tri[i], b = tri[i + 1], c = tri[i + 2];
                tri[w++] = a; tri[w++] = b; tri[w++] = c;
            }
            tri.RemoveRange(w, tri.Count - w);
        }

        /// <param name="radice">dove appendere le collisioni dei guard-rail dei viadotti</param>
        /// <param name="piano">strade e vernice, senza collisioni</param>
        public static System.Collections.IEnumerator Costruisci(List<Rilievo.Terrapieno> strati, OsmTownData data, Vector3 centro, MeshBatcher solid,
            SalentoMaterials mats, List<Mesh> nav, Transform radice, MeshBatcher piano)
        {
            GameObject rail = null;
            MeshBatcher urto = null;
            foreach (var t in strati)
            {
                if (t.genere == Rilievo.Terrapieno.Viadotto)
                {
                    if (!Fianchi(t, out var sin, out var des, out _)) { Debug.LogWarning("[Salento] viadotto senza due fianchi: non costruito"); continue; }
                    if (rail == null)
                    {
                        rail = new GameObject("Guard-rail (urto)");
                        rail.transform.SetParent(radice, false);
                        urto = new MeshBatcher(rail.transform, "Guard-rail", true, 200f);
                    }
                    var sotto = new List<(Vector2 a, Vector2 b, float larga)>();
                    foreach (var w in data.sottovie)
                        for (int i = 0; i + 3 < w.points.Count; i += 2)
                            sotto.Add((new Vector2(centro.x + w.points[i], centro.z + w.points[i + 1]), new Vector2(centro.x + w.points[i + 2], centro.z + w.points[i + 3]), w.width));
                    Viadotti.Impalcato(t, sin.da, sin.a, des.da, des.a, sotto, solid, urto, mats);
                }
                else if (t.ponte) Ponte(t, solid, mats, nav);
                else yield return Giro(t, solid, mats, nav);
                yield return null;
            }
            if (rail != null)
            {
                urto.Flush();
                foreach (var mr in rail.GetComponentsInChildren<MeshRenderer>()) mr.enabled = false;
            }
            foreach (var w in data.sottovie) Sottovia(w, centro, piano, mats);
            if (data.rampe != null)
                foreach (var r in data.rampe) Rampa(r, centro, solid, mats, nav);
            if (data.archi != null)
                foreach (var a in data.archi) Arco(a, centro, solid, mats);
            if (data.cataste != null)
                foreach (var c in data.cataste) Catasta(c, centro, solid, mats);
        }

        /// <summary>Blocchi di pietra leccese appena tagliati, in file e a strati come li lascia il muletto: qua e là in cima ne manca
        /// qualcuno. Ogni colonna poggia sul terreno che ha sotto.</summary>
        static void Catasta(OsmCatasta c, Vector3 centro, MeshBatcher solid, SalentoMaterials mats)
        {
            const float Lungo = 2.2f, Largo = 1.15f, Alto = 1.05f, Giunta = 0.05f;
            var mb = solid.Get(c.vecchia ? mats.BlocchiVecchi : mats.PareteCava); mb.posata = true;
            float g = c.giro * Mathf.Deg2Rad;
            Vector2 u = new Vector2(Mathf.Cos(g), Mathf.Sin(g)), v = new Vector2(-u.y, u.x), o = new Vector2(centro.x + c.x, centro.z + c.y);
            var rng = new System.Random((int)(c.x * 31f + c.y * 17f));
            var strati = new int[c.blocchi, c.file];
            var piede = new float[c.blocchi, c.file];
            Vector2 Posto(int i, int j, float du, float dv) => o + u * ((i - (c.blocchi - 1) * 0.5f) * Lungo + du) + v * ((j - (c.file - 1) * 0.5f) * Largo + dv);
            for (int i = 0; i < c.blocchi; i++)
                for (int j = 0; j < c.file; j++)
                {
                    double caso = rng.NextDouble();
                    strati[i, j] = caso < 0.05 ? c.alta - 2 : caso < 0.2 ? c.alta - 1 : c.alta;
                    float q = float.MaxValue;
                    for (int k = 0; k < 4; k++)
                    {
                        Vector2 p = Posto(i, j, k < 2 ? -Lungo * 0.5f : Lungo * 0.5f, k % 2 == 0 ? -Largo * 0.5f : Largo * 0.5f);
                        q = Mathf.Min(q, Rilievo.Quota(p.x, p.y));
                    }
                    piede[i, j] = q - 0.05f;
                }
            float Cima(int i, int j) => i < 0 || j < 0 || i >= c.blocchi || j >= c.file || strati[i, j] <= 0 ? float.MinValue : piede[i, j] + strati[i, j] * Alto;
            for (int i = 0; i < c.blocchi; i++)
                for (int j = 0; j < c.file; j++)
                    for (int k = 0; k < strati[i, j]; k++)
                    {
                        // un blocco chiuso da tutti i lati non si vede: si fanno solo quelli di fuori e quelli in cima
                        float giu = piede[i, j] + k * Alto, su = giu + Alto - 0.03f;
                        if (k < strati[i, j] - 1 && Mathf.Min(Mathf.Min(Cima(i - 1, j), Cima(i + 1, j)), Mathf.Min(Cima(i, j - 1), Cima(i, j + 1))) > su - 0.3f) continue;
                        float du = (float)rng.NextDouble() * 0.12f - 0.06f, dv = (float)rng.NextDouble() * 0.05f - 0.025f, s = (float)rng.NextDouble() * MetriTex;
                        float hu = Lungo * 0.5f - Giunta - 0.05f, hv = Largo * 0.5f - Giunta;
                        Vector3 P(float a, float b, float y) { Vector2 p = Posto(i, j, du + a, dv + b); return new Vector3(p.x, y, p.y); }
                        Vector3 nu = new Vector3(u.x, 0f, u.y), nv = new Vector3(v.x, 0f, v.y);
                        Faccia(mb, P(-hu, -hv, giu), P(-hu, -hv, su), P(hu, -hv, su), P(hu, -hv, giu), -nv, s, s + Lungo);
                        Faccia(mb, P(-hu, hv, giu), P(-hu, hv, su), P(hu, hv, su), P(hu, hv, giu), nv, s, s + Lungo);
                        Faccia(mb, P(-hu, -hv, giu), P(-hu, -hv, su), P(-hu, hv, su), P(-hu, hv, giu), -nu, s, s + Largo);
                        Faccia(mb, P(hu, -hv, giu), P(hu, -hv, su), P(hu, hv, su), P(hu, hv, giu), nu, s, s + Largo);
                        Faccia(mb, P(-hu, -hv, su), P(-hu, hv, su), P(hu, hv, su), P(hu, -hv, su), Vector3.up, s, s + Lungo);
                    }
        }

        /// <summary>I muri di uno strato: un pianoro li ha verso fuori, un fossato o una cava verso dentro.</summary>
        static System.Collections.IEnumerator Giro(Rilievo.Terrapieno t, MeshBatcher solid, SalentoMaterials mats, List<Mesh> nav)
        {
            var g = t.giro;
            int n = g.Length;
            float area = 0f;
            for (int i = 0; i < n; i++) { Vector2 a = g[i], b = g[(i + 1) % n]; area += a.x * b.y - b.x * a.y; }
            float verso = area > 0f != t.scavo ? 1f : -1f;
            // verso la parte bassa
            Vector2 Fuori(int i) { Vector2 d = (g[(i + 1) % n] - g[i % n]).normalized; return new Vector2(d.y, -d.x) * verso; }

            bool strada = t.genere == Rilievo.Terrapieno.Strada, marina = t.genere == Rilievo.Terrapieno.Lungomare;
            var fila = new List<Vector2>();        // strada: il filo del parapetto da una porta all'altra
            // si parte da un lato dopo una porta, così ogni tratto di muro è intero
            int da = 0;
            while (da < n && t.lati[(da + n - 1) % n] != Rilievo.Terrapieno.Porta) da++;
            float s = 0f;
            for (int k = 0; k < n; k++)
            {
                int i = (da + k) % n, prima = (i + n - 1) % n, dopo = (i + 1) % n;
                byte tipo = t.lati[i];
                if (tipo == Rilievo.Terrapieno.Porta) continue;
                Vector2 a = g[i], b = g[dopo], f = Fuori(i);
                Vector2 na = t.lati[prima] == Rilievo.Terrapieno.Porta ? f : Spigolo(Fuori(prima), f);
                Vector2 nb = t.lati[dopo] == Rilievo.Terrapieno.Porta ? f : Spigolo(f, Fuori(dopo));
                float lungo = (b - a).magnitude;
                int pezzi = Mathf.Max(1, Mathf.CeilToInt(lungo / Passo));
                var st = new Punto[pezzi + 1];
                for (int j = 0; j <= pezzi; j++)
                {
                    float u = j / (float)pezzi;
                    st[j] = new Punto { p = Vector2.Lerp(a, b, u), n = j == 0 ? na : j == pezzi ? nb : f, s = s + lungo * u };
                }
                s += lungo;
                if (strada)
                {
                    Fianco(t, t.altro[i], st, f, tipo == Rilievo.Terrapieno.Archi, solid, mats);
                    if (tipo != Rilievo.Terrapieno.Varco)
                    {
                        if (fila.Count == 0) fila.Add(a);
                        fila.Add(b);
                    }
                    if (tipo == Rilievo.Terrapieno.Varco || k == n - 1 || t.lati[dopo] == Rilievo.Terrapieno.Porta || t.lati[dopo] == Rilievo.Terrapieno.Varco)
                    {
                        Pilastrini(t, fila, verso, solid, mats);
                        fila.Clear();
                        yield return null;
                    }
                    continue;
                }
                if (marina)
                {
                    bool aperto = tipo != Rilievo.Terrapieno.Muro;
                    MuroMarina(t, st, f, aperto, t.lati[prima] != tipo, t.lati[dopo] != tipo, solid, mats);
                    if (tipo == Rilievo.Terrapieno.Scala) Scaletta(t, a, b, f, solid, mats, nav);
                    if (k % 24 == 23) yield return null;
                    continue;
                }
                if (t.genere == Rilievo.Terrapieno.Canale)
                {
                    MuroCanale(t, t.altro[i], st, f, tipo, t.lati[prima] != tipo, t.lati[dopo] != tipo, solid, mats);
                    if (tipo == Rilievo.Terrapieno.Scala) ScalettaCanale(t, t.altro[i], a, b, f, solid, mats, nav);
                    if (k % 24 == 23) yield return null;
                    continue;
                }
                Tratto(t, t.altro[i], st, f, tipo == Rilievo.Terrapieno.Varco,
                    t.lati[prima] != tipo, t.lati[dopo] != tipo, solid, mats);
                if (k % 24 == 23) yield return null;
            }
        }

        /// <summary>Normale all'angolo fra due lati, allungata perché le facce si incontrino (al massimo una volta e mezza).</summary>
        static Vector2 Spigolo(Vector2 a, Vector2 b)
        {
            Vector2 m = a + b;
            return m.sqrMagnitude < 0.05f ? b : m / Mathf.Max(m.sqrMagnitude * 0.5f, 0.67f);
        }

        /// <summary>Faccia di muro a corsi: la texture (12 corsi in 4 m) cambia posto ogni quattro corsi, sempre lungo una giunta,
        /// se no sui muri alti le stesse macchie tornavano in fila ogni quattro metri.</summary>
        static void Muro(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 verso, float s0, float s1)
        {
            Vector3 n = Vector3.Cross(b - a, c - a) + Vector3.Cross(c - a, d - a);
            if (n.sqrMagnitude < 1e-8f) return;
            bool gira = Vector3.Dot(n, verso) < 0f;
            n = gira ? -n.normalized : n.normalized;
            const float Corso = MetriTex / 12f, Fascia = Corso * 4f;
            float giu = Mathf.Min(Mathf.Min(a.y, b.y), Mathf.Min(c.y, d.y)), su = Mathf.Max(Mathf.Max(a.y, b.y), Mathf.Max(c.y, d.y));
            for (int k = Mathf.FloorToInt(giu / Fascia); k * Fascia < su - 0.001f; k++)
            {
                s_pezzo.Clear();
                s_pezzo.Add((a, s0)); s_pezzo.Add((b, s0)); s_pezzo.Add((c, s1)); s_pezzo.Add((d, s1));
                Affetta(k * Fascia, 1f);
                Affetta((k + 1) * Fascia, -1f);
                if (s_pezzo.Count < 3) continue;
                uint caso = (uint)(k + 64) * 2654435761u;
                float di = (caso >> 8 & 1023) / 1024f, sali = (caso >> 20) % 12 / 12f;
                int o = mb.vertices.Count;
                foreach (var (p, s) in s_pezzo)
                {
                    mb.vertices.Add(p); mb.normals.Add(n);
                    mb.uvs.Add(new Vector2(s / MetriTex + di, p.y / MetriTex + sali));
                }
                for (int i = 1; i + 1 < s_pezzo.Count; i++)
                {
                    mb.triangles.Add(o); mb.triangles.Add(o + (gira ? i + 1 : i)); mb.triangles.Add(o + (gira ? i : i + 1));
                }
            }
        }

        static readonly List<(Vector3 p, float s)> s_pezzo = new List<(Vector3, float)>(), s_poi = new List<(Vector3, float)>();

        const float FiloTaglio = 0.0005f;

        /// <summary>Tiene la parte di s_pezzo sopra (verso = 1) o sotto (-1) la quota y.</summary>
        static void Affetta(float y, float verso)
        {
            s_poi.Clear();
            for (int i = 0; i < s_pezzo.Count; i++)
            {
                var a = s_pezzo[i]; var b = s_pezzo[(i + 1) % s_pezzo.Count];
                float da = (a.p.y - y) * verso, db = (b.p.y - y) * verso;
                // uno spigolo a meno di mezzo millimetro dal taglio ci sta sopra: tolto, restava un buco nel muro
                if (da >= -FiloTaglio) s_poi.Add(a);
                if ((da > FiloTaglio && db < -FiloTaglio) || (da < -FiloTaglio && db > FiloTaglio))
                {
                    // sempre dal più basso: due facce vicine tagliano il lato comune nello stesso punto
                    var (g, h) = a.p.y < b.p.y ? (a, b) : (b, a);
                    float u = (y - g.p.y) / (h.p.y - g.p.y);
                    var p = Vector3.LerpUnclamped(g.p, h.p, u);
                    p.y = y;
                    s_poi.Add((p, Mathf.LerpUnclamped(g.s, h.s, u)));
                }
            }
            s_pezzo.Clear();
            s_pezzo.AddRange(s_poi);
        }

        static Vector3 F(Punto x, float o, float y) => new Vector3(x.p.x + x.n.x * o, y, x.p.y + x.n.y * o);

        static void Tratto(Rilievo.Terrapieno t, int altro, Punto[] st, Vector2 fuori, bool varco, bool tappoDa, bool tappoA, MeshBatcher solid, SalentoMaterials mats)
        {
            // sotto il castello la stessa pietra della sua scarpa: il basamento ne è la continuazione
            bool castello = t.genere == Rilievo.Terrapieno.Basamento;
            bool cava = t.genere == Rilievo.Terrapieno.Cava;      // pietra tagliata a filo: niente scarpa, toro o parapetto
            var muro = solid.Get(cava ? mats.PareteCava : castello ? mats.MuraCastello : mats.Mura); muro.posata = true;
            var cordone = solid.Get(mats.MuraCordone); cordone.posata = true;
            Vector3 nf = new Vector3(fuori.x, 0f, fuori.y);
            bool fossato = t.scavo;
            float Alta(Vector2 p) => fossato ? Rilievo.QuotaStrato(p.x, p.y, altro) : t.Quota(p.x, p.y);
            float Bassa(Vector2 p) => fossato ? t.Quota(p.x, p.y) : Rilievo.QuotaStrato(p.x, p.y, altro);
            for (int j = 0; j + 1 < st.Length; j++)
            {
                Punto a = st[j], b = st[j + 1];
                float qa = Alta(a.p), qb = Alta(b.p);
                float ba = Bassa(a.p + a.n * 1.2f), bb = Bassa(b.p + b.n * 1.2f);
                float pa = ba < 0.05f ? -1.4f : ba - 0.6f, pb = bb < 0.05f ? -1.4f : bb - 0.6f;       // piede: a riva scende sott'acqua
                // la scarpa sale per due terzi e rientra di dieci centimetri al metro
                float ha = Mathf.Max(0f, qa - ba) * 0.66f, hb = Mathf.Max(0f, qb - bb) * 0.66f;
                if (cava) Muro(muro, F(a, 0f, pa), F(a, 0f, qa), F(b, 0f, qb), F(b, 0f, pb), nf, a.s, b.s);
                else if (castello) Muro(muro, F(a, ha * 0.10f, pa), F(a, 0f, qa), F(b, 0f, qb), F(b, hb * 0.10f, pb), nf, a.s, b.s);
                else
                {
                    Muro(muro, F(a, ha * 0.10f, pa), F(a, 0f, ba + ha), F(b, 0f, bb + hb), F(b, hb * 0.10f, pb), nf, a.s, b.s);
                    Muro(muro, F(a, 0f, ba + ha), F(a, 0f, qa), F(b, 0f, qb), F(b, 0f, bb + hb), nf, a.s, b.s);
                }
                if (varco || cava) continue;
                Parapetti(muro, cordone, a, b, qa, qb, nf);
                if (qa - ba >= 1.5f || qb - bb >= 1.5f) Toro(cordone, a, b, qa, qb, nf);
            }
            if (varco || cava) return;
            if (tappoDa) Tappo(Alta(st[0].p), st[0], st[0].p - st[st.Length - 1].p, muro);
            if (tappoA) Tappo(Alta(st[st.Length - 1].p), st[st.Length - 1], st[st.Length - 1].p - st[0].p, muro);
        }

        /// <summary>Il parapetto sopra il filo del muro, con la sua copertina.</summary>
        static void Parapetti(MeshBuilder muro, MeshBuilder cordone, Punto a, Punto b, float qa, float qb, Vector3 nf)
        {
            Muro(muro, F(a, 0f, qa), F(a, 0f, qa + Parapetto), F(b, 0f, qb + Parapetto), F(b, 0f, qb), nf, a.s, b.s);
            Muro(muro, F(a, -Spesso, qa - 0.3f), F(a, -Spesso, qa + Parapetto), F(b, -Spesso, qb + Parapetto), F(b, -Spesso, qb - 0.3f), -nf, a.s, b.s);
            Faccia(cordone, F(a, 0.05f, qa + Parapetto), F(a, -Spesso - 0.05f, qa + Parapetto), F(b, -Spesso - 0.05f, qb + Parapetto), F(b, 0.05f, qb + Parapetto), Vector3.up, a.s, b.s);
        }

        /// <summary>Il cordone: tre facce che fanno un mezzo tondo all'altezza della strada.</summary>
        static void Toro(MeshBuilder cordone, Punto a, Punto b, float qa, float qb, Vector3 nf)
        {
            Faccia(cordone, F(a, 0f, qa - 0.22f), F(a, 0.16f, qa - 0.12f), F(b, 0.16f, qb - 0.12f), F(b, 0f, qb - 0.22f), nf + Vector3.down, a.s, b.s);
            Faccia(cordone, F(a, 0.16f, qa - 0.12f), F(a, 0.16f, qa + 0.04f), F(b, 0.16f, qb + 0.04f), F(b, 0.16f, qb - 0.12f), nf, a.s, b.s);
            Faccia(cordone, F(a, 0.16f, qa + 0.04f), F(a, 0f, qa + 0.14f), F(b, 0f, qb + 0.14f), F(b, 0.16f, qb + 0.04f), nf + Vector3.up, a.s, b.s);
        }

        /// <summary>Chiude il parapetto dove finisce (a una porta o a un varco).</summary>
        static void Tappo(float q, Punto x, Vector2 verso, MeshBuilder mb)
        {
            Muro(mb, F(x, 0f, q - 0.5f), F(x, 0f, q + Parapetto), F(x, -Spesso, q + Parapetto), F(x, -Spesso, q - 0.5f), new Vector3(verso.x, 0f, verso.y), 0f, Spesso);
        }

        // ------------------------------------------------------------------ lungomare (Santa Maria al Bagno)

        /// <summary>Muretto del lungomare: ci si siede e si scavalca (Ped.TryVault).</summary>
        const float Muretto = 0.75f, SpessoMuretto = 0.45f;

        /// <summary>Il muro dritto fra la passeggiata e gli scogli, col muretto sopra e la copertina di pietra.</summary>
        static void MuroMarina(Rilievo.Terrapieno t, Punto[] st, Vector2 fuori, bool aperto, bool tappoDa, bool tappoA, MeshBatcher solid, SalentoMaterials mats)
        {
            // sotto il muro può esserci un altro strato (a Castro la strada del porto sotto la piazza): vale il più basso
            float Sotto(Punto x)
            {
                float px = x.p.x + x.n.x * 0.6f, pz = x.p.y + x.n.y * 0.6f;
                return Mathf.Min(Rilievo.QuotaBassa(px, pz), Rilievo.Quota(px, pz)) - 0.5f;
            }
            ConMuretto(st, p => t.Quota(p.x, p.y), Sotto, fuori, aperto, tappoDa, tappoA, solid.Get(mats.Mura), solid.Get(mats.MuraCordone));
        }

        /// <summary>Muro dritto dal piede alla cima, col muretto basso sopra (se non è aperto) e la sua copertina.</summary>
        static void ConMuretto(Punto[] st, System.Func<Vector2, float> cima, System.Func<Punto, float> piede, Vector2 fuori, bool aperto, bool tappoDa, bool tappoA,
            MeshBuilder muro, MeshBuilder cordone)
        {
            muro.posata = true; cordone.posata = true;
            Vector3 nf = new Vector3(fuori.x, 0f, fuori.y);
            const float S = SpessoMuretto;
            for (int j = 0; j + 1 < st.Length; j++)
            {
                Punto a = st[j], b = st[j + 1];
                float qa = cima(a.p), qb = cima(b.p);
                float su = aperto ? 0f : Muretto;
                float pa = piede(a), pb = piede(b);
                if (Mathf.Abs(pa - pb) > 1f) pa = pb = Mathf.Min(pa, pb);       // qui sotto cambia strato: giù fino al più basso
                Muro(muro, F(a, 0f, Mathf.Min(pa, qa - 0.3f)), F(a, 0f, qa + su), F(b, 0f, qb + su), F(b, 0f, Mathf.Min(pb, qb - 0.3f)), nf, a.s, b.s);
                if (aperto) continue;
                Muro(muro, F(a, -S, qa - 0.3f), F(a, -S, qa + su), F(b, -S, qb + su), F(b, -S, qb - 0.3f), -nf, a.s, b.s);
                // copertina: un dito in fuori dai due lati, alta otto centimetri
                float ca = qa + su, cb = qb + su;
                Faccia(cordone, F(a, 0.05f, ca + 0.08f), F(a, -S - 0.05f, ca + 0.08f), F(b, -S - 0.05f, cb + 0.08f), F(b, 0.05f, cb + 0.08f), Vector3.up, a.s, b.s);
                Faccia(cordone, F(a, 0.05f, ca), F(a, 0.05f, ca + 0.08f), F(b, 0.05f, cb + 0.08f), F(b, 0.05f, cb), nf, a.s, b.s);
                Faccia(cordone, F(a, -S - 0.05f, ca), F(a, -S - 0.05f, ca + 0.08f), F(b, -S - 0.05f, cb + 0.08f), F(b, -S - 0.05f, cb), -nf, a.s, b.s);
            }
            if (aperto) return;
            void Capo(Punto x, Vector2 verso)
            {
                float q = cima(x.p);
                Muro(muro, F(x, 0.05f, q - 0.5f), F(x, 0.05f, q + Muretto + 0.08f), F(x, -S - 0.05f, q + Muretto + 0.08f), F(x, -S - 0.05f, q - 0.5f), new Vector3(verso.x, 0f, verso.y), 0f, S);
            }
            if (tappoDa) Capo(st[0], st[0].p - st[st.Length - 1].p);
            if (tappoA) Capo(st[st.Length - 1], st[st.Length - 1].p - st[0].p);
        }

        // ------------------------------------------------------------------ canale (Torre San Giovanni)

        /// <summary>Lo spessore del piano di un ponte sul canale.</summary>
        const float Soletta = 0.55f;

        /// <summary>Sponda di un canale: muro dritto dalla via al fondo, col muretto basso. Fuori dal lungomare (varco) il canale è
        /// tagliato nello scoglio: niente muretto.</summary>
        static void MuroCanale(Rilievo.Terrapieno t, int altro, Punto[] st, Vector2 fuori, byte tipo, bool tappoDa, bool tappoA, MeshBatcher solid, SalentoMaterials mats)
        {
            bool scoglio = tipo == Rilievo.Terrapieno.Varco;
            ConMuretto(st, p => Rilievo.QuotaStrato(p.x, p.y, altro), x => t.Quota(x.p.x, x.p.y) - 0.5f, fuori, tipo != Rilievo.Terrapieno.Muro, tappoDa, tappoA,
                solid.Get(scoglio ? mats.Scogliera : mats.Mura), solid.Get(mats.MuraCordone));
        }

        /// <summary>Scaletta lungo la sponda: un pianerottolo dietro l'apertura del muretto (a, b), poi i gradini che scendono sempre lungo il muro,
        /// oltre b, fino al fondo. Senza, chi cade nel canale non risale.</summary>
        static void ScalettaCanale(Rilievo.Terrapieno t, int altro, Vector2 a, Vector2 b, Vector2 fuori, MeshBatcher solid, SalentoMaterials mats, List<Mesh> nav)
        {
            const float Pedata = 0.30f, Largo = 1.3f;
            var muro = solid.Get(mats.Mura); muro.posata = true;
            var piano = solid.Get(mats.MuraPiano); piano.posata = true;
            Vector2 asse = (b - a).normalized;
            Vector3 nf = new Vector3(fuori.x, 0f, fuori.y), lungo = new Vector3(asse.x, 0f, asse.y);
            float primo = (b - a).magnitude, cima = Mathf.Min(Rilievo.QuotaStrato(a.x, a.y, altro), Rilievo.QuotaStrato(b.x, b.y, altro));
            float fondo = t.Quota(b.x + fuori.x, b.y + fuori.y);
            int n = Mathf.Max(1, Mathf.RoundToInt((cima - fondo) / 0.17f));
            float alzata = (cima - fondo) / n;
            Vector3 P(float x, float d, float y) => new Vector3(a.x, 0f, a.y) + lungo * x + nf * d + Vector3.up * y;
            for (int k = 0; k < n; k++)
            {
                float y = cima - k * alzata, x0 = k == 0 ? 0f : primo + (k - 1) * Pedata, x1 = primo + k * Pedata;
                Faccia(piano, P(x0, 0f, y), P(x1, 0f, y), P(x1, Largo, y), P(x0, Largo, y), Vector3.up, x0, x1);
                Muro(muro, P(x0, Largo, fondo - 0.4f), P(x0, Largo, y), P(x1, Largo, y), P(x1, Largo, fondo - 0.4f), nf, x0, x1);
                Muro(muro, P(x1, 0f, y - alzata), P(x1, 0f, y), P(x1, Largo, y), P(x1, Largo, y - alzata), lungo, 0f, Largo);
            }
            Muro(muro, P(0f, 0f, fondo - 0.4f), P(0f, 0f, cima), P(0f, Largo, cima), P(0f, Largo, fondo - 0.4f), -lungo, 0f, Largo);
            var navm = new MeshBuilder();
            float fine = primo + n * Pedata;
            Faccia(navm, P(0f, -0.3f, cima + 0.02f), P(primo, -0.3f, cima + 0.02f), P(primo, Largo, cima + 0.02f), P(0f, Largo, cima + 0.02f), Vector3.up, 0f, 1f);
            Faccia(navm, P(primo, 0f, cima + 0.02f), P(fine, 0f, fondo + 0.02f), P(fine, Largo, fondo + 0.02f), P(primo, Largo, cima + 0.02f), Vector3.up, 0f, 1f);
            nav?.Add(navm.ToMesh("NavMesh scaletta"));
        }

        /// <summary>Ponte piatto di una strada sul canale: soletta, due spalle, il muretto delle sponde che continua sui fianchi. Sotto ci si passa.</summary>
        static void PontePiatto(Rilievo.Terrapieno t, (Vector2 da, Vector2 a) sin, (Vector2 da, Vector2 a) des, int sotto, MeshBatcher solid, SalentoMaterials mats, List<Mesh> nav)
        {
            var muro = solid.Get(mats.Mura); muro.posata = true;
            Vector2 asse = ((sin.a - sin.da).normalized + (des.a - des.da).normalized).normalized;
            float Piano(Vector2 p) => t.Quota(p.x, p.y);
            Vector3 V(Vector2 p, float y) => new Vector3(p.x, y, p.y);
            foreach (bool sinistra in new[] { true, false })
            {
                var l = sinistra ? sin : des; var di_la = sinistra ? des : sin;
                Vector2 d = (l.a - l.da).normalized, n = new Vector2(d.y, -d.x);
                if (Vector2.Dot(n, l.da - di_la.da) < 0f) n = -n;
                float lungo = (l.a - l.da).magnitude;
                int pezzi = Mathf.Max(1, Mathf.CeilToInt(lungo / Passo));
                var st = new Punto[pezzi + 1];
                for (int j = 0; j <= pezzi; j++) st[j] = new Punto { p = Vector2.Lerp(l.da, l.a, j / (float)pezzi), n = n, s = lungo * j / pezzi };
                ConMuretto(st, Piano, x => Piano(x.p) - Soletta, n, false, true, true, muro, solid.Get(mats.MuraCordone));
            }
            int nu = Mathf.Max(1, Mathf.CeilToInt((sin.a - sin.da).magnitude / Passo)), nv = Mathf.Max(1, Mathf.CeilToInt((sin.da - des.da).magnitude / Passo));
            Vector2 G(int i, int j) => Vector2.Lerp(Vector2.Lerp(sin.da, sin.a, i / (float)nu), Vector2.Lerp(des.da, des.a, i / (float)nu), j / (float)nv);
            for (int j = 0; j < nv; j++)
            {
                for (int i = 0; i < nu; i++)      // la soletta, vista da sotto
                {
                    Vector2 a = G(i, j), b = G(i + 1, j), c = G(i + 1, j + 1), e = G(i, j + 1);
                    Faccia(muro, V(a, Piano(a) - Soletta), V(b, Piano(b) - Soletta), V(c, Piano(c) - Soletta), V(e, Piano(e) - Soletta), Vector3.down, i * Passo, (i + 1) * Passo);
                }
                foreach (int i in new[] { 0, nu })      // le spalle
                {
                    Vector2 a = G(i, j), b = G(i, j + 1), v = i == 0 ? asse : -asse;
                    float ga = Rilievo.QuotaStrato(a.x, a.y, sotto) - 0.5f, gb = Rilievo.QuotaStrato(b.x, b.y, sotto) - 0.5f;
                    Muro(muro, V(a, ga), V(a, Piano(a) - Soletta), V(b, Piano(b) - Soletta), V(b, gb), new Vector3(v.x, 0f, v.y), j * Passo, (j + 1) * Passo);
                }
            }
            var navm = new MeshBuilder();
            SuoloSotto(navm, sin, des, sotto, 0f, 1f, 0.3f);
            nav?.Add(navm.ToMesh("NavMesh sotto il ponte"));
        }

        /// <summary>Scaletta di pietra dritta davanti a un'apertura del muretto: scende verso il mare finché trova gli scogli o la sabbia.</summary>
        static void Scaletta(Rilievo.Terrapieno t, Vector2 a, Vector2 b, Vector2 fuori, MeshBatcher solid, SalentoMaterials mats, List<Mesh> nav)
        {
            const float Alzata = 0.17f, Pedata = 0.30f;
            var muro = solid.Get(mats.Mura); muro.posata = true;
            var piano = solid.Get(mats.MuraPiano); piano.posata = true;
            Vector3 nf = new Vector3(fuori.x, 0f, fuori.y), lungo = new Vector3(b.x - a.x, 0f, b.y - a.y);
            float largo = lungo.magnitude, cima = Mathf.Min(t.Quota(a.x, a.y), t.Quota(b.x, b.y));
            lungo /= largo;
            Vector3 P(float x, float d, float y) => new Vector3(a.x, 0f, a.y) + lungo * x + nf * d + Vector3.up * y;
            float Terra(float d)
            {
                Vector3 p = P(0f, d, 0f), m = P(largo * 0.5f, d, 0f), q = P(largo, d, 0f);
                return Mathf.Max(Rilievo.QuotaBassa(m.x, m.z), Mathf.Min(Rilievo.QuotaBassa(p.x, p.z), Rilievo.QuotaBassa(q.x, q.z)));
            }
            int n = 1;
            while (n < 60 && cima - n * Alzata > Terra(n * Pedata) + 0.05f) n++;
            float Giu(float d) => Mathf.Min(Terra(d), cima - Alzata) - 0.6f;
            for (int k = 0; k < n; k++)
            {
                float y = cima - k * Alzata, d0 = k * Pedata, d1 = d0 + Pedata, y1 = y - Alzata;
                Muro(muro, P(0f, d0, y1), P(0f, d0, y), P(largo, d0, y), P(largo, d0, y1), nf, 0f, largo);
                Faccia(piano, P(0f, d0, y1), P(0f, d1, y1), P(largo, d1, y1), P(largo, d0, y1), Vector3.up, 0f, largo);
                Muro(muro, P(0f, d0, Giu(d0)), P(0f, d0, y1), P(0f, d1, y1), P(0f, d1, Giu(d1)), -lungo, d0, d1);
                Muro(muro, P(largo, d0, Giu(d0)), P(largo, d0, y1), P(largo, d1, y1), P(largo, d1, Giu(d1)), lungo, d0, d1);
            }
            float fine = n * Pedata, ultimo = cima - n * Alzata;
            Muro(muro, P(0f, fine, Giu(fine)), P(0f, fine, ultimo), P(largo, fine, ultimo), P(largo, fine, Giu(fine)), nf, 0f, largo);
            var navm = new MeshBuilder();
            Faccia(navm, P(0f, -0.3f, cima + 0.02f), P(0f, 0f, cima + 0.02f), P(largo, 0f, cima + 0.02f), P(largo, -0.3f, cima + 0.02f), Vector3.up, 0f, largo);
            Faccia(navm, P(0f, 0f, cima + 0.02f), P(0f, fine, ultimo + 0.02f), P(largo, fine, ultimo + 0.02f), P(largo, 0f, cima + 0.02f), Vector3.up, 0f, largo);
            nav?.Add(navm.ToMesh("NavMesh scaletta"));
        }

        // ------------------------------------------------------------------ strade rialzate (il ponte del Seicento)

        /// <summary>Il fianco di una strada rialzata: muro dritto di pietra gialla e lastra sporgente al piano della via. Sull'acqua
        /// (archi) ci sono le arcate: basse, tutte uguali, una ogni nove metri e mezzo dalla parte dove la strada è più alta,
        /// finché ci stanno. Dentro è buio: dietro c'è la massicciata della ferrovia.</summary>
        static void Fianco(Rilievo.Terrapieno t, int altro, Punto[] st, Vector2 fuori, bool archi, MeshBatcher solid, SalentoMaterials mats)
        {
            var muro = solid.Get(mats.MuraPonte); muro.posata = true;
            var lastra = solid.Get(mats.MuraCimasa); lastra.posata = true;
            Vector3 nf = new Vector3(fuori.x, 0f, fuori.y);
            float Piede(Punto x)
            {
                float q = Rilievo.QuotaStrato(x.p.x + x.n.x, x.p.y + x.n.y, altro);
                return archi ? -3.2f : q < 0.05f ? -1.4f : q - 0.6f;
            }
            float Piano(Punto x) => t.Quota(x.p.x, x.p.y);
            for (int j = 0; j + 1 < st.Length; j++)
            {
                Punto a = st[j], b = st[j + 1];
                float qa = Piano(a), qb = Piano(b);
                if (!archi) Muro(muro, F(a, 0f, Piede(a)), F(a, 0f, qa), F(b, 0f, qb), F(b, 0f, Piede(b)), nf, a.s, b.s);
                Faccia(lastra, F(a, 0f, qa - 0.12f), F(a, 0.13f, qa - 0.12f), F(b, 0.13f, qb - 0.12f), F(b, 0f, qb - 0.12f), Vector3.down, a.s, b.s);
                Faccia(lastra, F(a, 0.13f, qa - 0.12f), F(a, 0.13f, qa + 0.05f), F(b, 0.13f, qb + 0.05f), F(b, 0.13f, qb - 0.12f), nf, a.s, b.s);
                Faccia(lastra, F(a, 0.13f, qa + 0.05f), F(a, -0.6f, qa + 0.05f), F(b, -0.6f, qb + 0.05f), F(b, 0.13f, qb + 0.05f), Vector3.up, a.s, b.s);
            }
            if (!archi) return;

            const float Passo = 9.5f, Prima = 4.1f, Mezza = 2.75f, Imposta = -0.85f, Dentro = 6f;
            Punto da = st[0], fine = st[st.Length - 1];
            float lungo = fine.s - da.s, s0 = da.s;
            bool alRovescio = Piano(fine) > Piano(da);
            Punto X(float x)
            {
                float u = alRovescio ? 1f - x / lungo : x / lungo;
                return new Punto { p = Vector2.Lerp(da.p, fine.p, u), n = fuori, s = s0 + u * lungo };
            }
            Vector2 asse = (X(1f).p - X(0f).p).normalized;
            var buio = solid.Get(mats.MuraBuio); buio.posata = true;
            float fatto = 0f;
            void Pieno(float x0, float x1)
            {
                int n = Mathf.Max(1, Mathf.CeilToInt((x1 - x0) / 3f));
                for (int i = 0; i < n; i++)
                {
                    Punto a = X(Mathf.Lerp(x0, x1, i / (float)n)), b = X(Mathf.Lerp(x0, x1, (i + 1) / (float)n));
                    Muro(muro, F(a, 0f, -3.2f), F(a, 0f, Piano(a)), F(b, 0f, Piano(b)), F(b, 0f, -3.2f), nf, a.s, b.s);
                }
            }
            for (int k = 0; Prima + k * Passo + Mezza < lungo; k++)
            {
                float xm = Prima + k * Passo, chiave = Mathf.Min(Piano(X(xm)) - 0.62f, 1.05f);
                if (chiave < 0.72f) break;                     // la strada scende verso la riva: l'arco non ci sta più
                Pieno(fatto, xm - Mezza);
                fatto = xm + Mezza;
                const int Conci = 12;
                float monta = chiave - Imposta;
                (float x, float y) Arco(int j, float fuori2)
                {
                    float a = Mathf.PI * j / Conci;
                    return (xm - Mathf.Cos(a) * (Mezza + fuori2), Imposta + Mathf.Sin(a) * (monta + fuori2));
                }
                for (int j = 0; j < Conci; j++)
                {
                    var (xa, ya) = Arco(j, 0f); var (xb, yb) = Arco(j + 1, 0f);
                    Punto a = X(xa), b = X(xb);
                    Muro(muro, F(a, 0f, ya), F(a, 0f, Piano(a)), F(b, 0f, Piano(b)), F(b, 0f, yb), nf, a.s, b.s);
                    // i conci dell'arco, un dito in fuori: la texture li segue per il lungo
                    var (ea, fa) = Arco(j, 0.36f); var (eb, fb) = Arco(j + 1, 0.36f);
                    Punto oa = X(ea), ob = X(eb);
                    Ghiera(muro, F(a, 0.035f, ya), F(oa, 0.035f, fa), F(ob, 0.035f, fb), F(b, 0.035f, yb), nf, (k * 5 + j) * 0.55f);
                    // la volta: pietra all'ingresso, poi il buio
                    Vector2 giu = asse * ((xm - (xa + xb) * 0.5f) * 0.4f);
                    Vector3 sotto = new Vector3(giu.x, -1f, giu.y);
                    Faccia(muro, F(a, 0.035f, ya), F(a, -1.3f, ya), F(b, -1.3f, yb), F(b, 0.035f, yb), sotto, 0f, (F(a, 0f, ya) - F(b, 0f, yb)).magnitude);
                    Faccia(buio, F(a, -1.3f, ya), F(a, -Dentro, ya), F(b, -Dentro, yb), F(b, -1.3f, yb), sotto, 0f, 1f);
                    Faccia(buio, F(a, -Dentro, -3.2f), F(a, -Dentro, ya), F(b, -Dentro, yb), F(b, -Dentro, -3.2f), nf, 0f, 1f);
                }
                foreach (float lato in new[] { -1f, 1f })      // i fianchi, sotto il pelo dell'acqua
                {
                    Punto p = X(xm + lato * Mezza);
                    Faccia(muro, F(p, 0f, -3.2f), F(p, 0f, Imposta), F(p, -Dentro, Imposta), F(p, -Dentro, -3.2f), new Vector3(asse.x, 0f, asse.y) * -lato, 0f, Dentro);
                }
            }
            Pieno(fatto, lungo);
        }

        /// <summary>Un concio dell'arco: un corso della texture, girato lungo la curva.</summary>
        static void Ghiera(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 verso, float s)
        {
            int o = mb.vertices.Count;
            Faccia(mb, a, b, c, d, verso, 0f, 1f);
            if (mb.vertices.Count == o) return;
            float u0 = s / MetriTex, u1 = u0 + (d - a).magnitude / MetriTex;
            mb.uvs[o] = new Vector2(u0, 0.004f); mb.uvs[o + 1] = new Vector2(u0, 0.08f);
            mb.uvs[o + 2] = new Vector2(u1, 0.08f); mb.uvs[o + 3] = new Vector2(u1, 0.004f);
        }

        /// <summary>Il parapetto della strada: pilastrini intonacati di bianco con la cimasa di pietra e, in mezzo, la ringhiera di
        /// ferro a croci. Segue il filo del muro da una porta all'altra.</summary>
        static void Pilastrini(Rilievo.Terrapieno t, List<Vector2> filo, float verso, MeshBatcher solid, SalentoMaterials mats)
        {
            if (filo.Count < 2) return;
            float tot = 0f;
            for (int i = 0; i + 1 < filo.Count; i++) tot += (filo[i + 1] - filo[i]).magnitude;
            const float Largo = 0.9f, Fondo = 0.46f, Alto = 0.95f, Asse = 0.29f;
            if (tot < Largo) return;
            var bianco = solid.Get(mats.MuraPilastrini); bianco.posata = true;
            var cima = solid.Get(mats.MuraCimasa); cima.posata = true;
            var ferro = solid.Get(mats.MuraRinghiera); ferro.posata = true;
            Vector2 Su(float s, out Vector2 dir)
            {
                dir = Vector2.right;
                for (int i = 0; i + 1 < filo.Count; i++)
                {
                    Vector2 d = filo[i + 1] - filo[i];
                    float l = d.magnitude;
                    if (l < 0.01f) continue;
                    dir = d / l;
                    if (s <= l || i + 2 == filo.Count) return filo[i] + dir * Mathf.Min(s, l);
                    s -= l;
                }
                return filo[filo.Count - 1];
            }
            Vector3 P(float s)     // sull'asse del parapetto, al piano della strada
            {
                Vector2 p = Su(s, out var d) - new Vector2(d.y, -d.x) * (verso * Asse);
                return new Vector3(p.x, t.Quota(p.x, p.y), p.y);
            }
            int campate = Mathf.Max(1, Mathf.RoundToInt((tot - Largo) / 5.3f));
            float passo = (tot - Largo) / campate;
            for (int k = 0; k <= campate; k++)
            {
                float s = Largo * 0.5f + passo * k;
                Vector3 c = P(s);
                Vector3 dir = (P(s + 0.3f) - P(s - 0.3f)); dir.y = 0f; dir.Normalize();
                Pilastro(bianco, c, dir, Largo, Fondo, -0.35f, Alto);
                Pilastro(cima, c, dir, Largo + 0.16f, Fondo + 0.16f, Alto, Alto + 0.12f);
                if (k == campate) break;
                // tre croci fra un pilastrino e l'altro
                float da = s + Largo * 0.5f - 0.02f, a = s + passo - Largo * 0.5f + 0.02f;
                const int Croci = 3;
                for (int j = 0; j < Croci; j++)
                {
                    Vector3 p = P(Mathf.Lerp(da, a, j / (float)Croci)), q = P(Mathf.Lerp(da, a, (j + 1) / (float)Croci));
                    Vector3 su = Vector3.up * 0.9f, giu = Vector3.up * 0.14f;
                    Barra(ferro, p + su, q + su, 0.07f, 0.045f);
                    Barra(ferro, p + giu, q + giu, 0.045f, 0.04f);
                    Barra(ferro, p + giu, q + su, 0.022f, 0.038f);
                    Barra(ferro, p + su, q + giu, 0.022f, 0.038f);
                    if (j > 0) Barra(ferro, p, p + su, 0.045f, 0.045f);
                }
            }
        }

        /// <summary>Scatola in piedi attorno a c, da y0 a y1 sopra di lui, col lato lungo verso dir.</summary>
        static void Pilastro(MeshBuilder mb, Vector3 c, Vector3 dir, float largo, float fondo, float y0, float y1)
        {
            Vector3 d = dir * (largo * 0.5f), n = new Vector3(dir.z, 0f, -dir.x) * (fondo * 0.5f), a = c + Vector3.up * y0, b = c + Vector3.up * y1;
            Faccia(mb, a - d + n, b - d + n, b + d + n, a + d + n, n, 0f, largo);
            Faccia(mb, a - d - n, b - d - n, b + d - n, a + d - n, -n, 0f, largo);
            Faccia(mb, a + d - n, b + d - n, b + d + n, a + d + n, d, 0f, fondo);
            Faccia(mb, a - d - n, b - d - n, b - d + n, a - d + n, -d, 0f, fondo);
            Faccia(mb, b - d - n, b - d + n, b + d + n, b + d - n, Vector3.up, 0f, fondo);
            if (y0 > 0f) Faccia(mb, a - d - n, a - d + n, a + d + n, a + d - n, Vector3.down, 0f, fondo);
        }

        /// <summary>Barra di ferro da a a b: larga (di traverso) e alta; senza testate.</summary>
        static void Barra(MeshBuilder mb, Vector3 a, Vector3 b, float largo, float alto)
        {
            Vector3 d = (b - a).normalized;
            Vector3 n = Mathf.Abs(d.y) > 0.95f ? Vector3.right : Vector3.Cross(Vector3.up, d).normalized, u = Vector3.Cross(d, n).normalized;
            n *= largo * 0.5f; u *= alto * 0.5f;
            Faccia(mb, a + n - u, a + n + u, b + n + u, b + n - u, n, 0f, 1f);
            Faccia(mb, a - n - u, a - n + u, b - n + u, b - n - u, -n, 0f, 1f);
            Faccia(mb, a - n + u, a + n + u, b + n + u, b - n + u, u, 0f, 1f);
            Faccia(mb, a - n - u, a + n - u, b + n - u, b - n - u, -u, 0f, 1f);
        }

        // ------------------------------------------------------------------ ponti e porte

        /// <summary>I due fianchi del ponte (da un capo all'altro, nello stesso verso) e lo strato che ci passa sotto.</summary>
        static bool Fianchi(Rilievo.Terrapieno t, out (Vector2 da, Vector2 a) sin, out (Vector2 da, Vector2 a) des, out int sotto)
        {
            var g = t.giro;
            int n = g.Length;
            sin = des = default;
            sotto = 0;
            var tratti = new List<(Vector2 da, Vector2 a)>();
            for (int i = 0; i < n; i++)
            {
                if (t.lati[i] != Rilievo.Terrapieno.Arcata || t.lati[(i + n - 1) % n] == Rilievo.Terrapieno.Arcata) continue;
                int j = i;
                while (t.lati[(j + 1) % n] == Rilievo.Terrapieno.Arcata && j - i < n) j++;
                tratti.Add((g[i], g[(j + 1) % n]));
                sotto = t.altro[i];
            }
            if (tratti.Count != 2) return false;
            sin = tratti[0];
            des = (tratti[1].a, tratti[1].da);
            return true;
        }

        /// <summary>Il suolo che passa sotto un ponte, fra le frazioni u0 e u1 della sua lunghezza.</summary>
        static void SuoloSotto(MeshBuilder mb, (Vector2 da, Vector2 a) sin, (Vector2 da, Vector2 a) des, int strato, float u0, float u1, float oltre)
        {
            int nu = Mathf.Max(1, Mathf.CeilToInt((sin.a - sin.da).magnitude * (u1 - u0) / 2f)), nv = Mathf.Max(1, Mathf.CeilToInt((sin.da - des.da).magnitude / 2f));
            Vector3 P(int i, int j)
            {
                float u = Mathf.Lerp(u0, u1, i / (float)nu);
                Vector2 a = Vector2.Lerp(sin.da, sin.a, u), b = Vector2.Lerp(des.da, des.a, u), d = (b - a).normalized;
                Vector2 p = Vector2.Lerp(a - d * oltre, b + d * oltre, j / (float)nv);
                // appena sotto il suolo attorno: dove si sovrappongono si vede quello
                return new Vector3(p.x, Rilievo.QuotaStrato(p.x, p.y, strato) - 0.015f, p.y);
            }
            for (int i = 0; i < nu; i++)
                for (int j = 0; j < nv; j++) Faccia(mb, P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), Vector3.up, 0f, 1f);
        }

        /// <summary>Il pezzo di una via che passa sotto un viadotto, steso sul terreno: le altre le posa MeshBatcher, che lì le porterebbe sul
        /// piano. Comincia e finisce dove si ferma la via (Tools/terrapieni.py, sotto_i_viadotti).</summary>
        static void Sottovia(OsmWay w, Vector3 centro, MeshBatcher piano, SalentoMaterials mats)
        {
            float sotto = 0f;
            Material m = w.kind == "track" ? mats.Sterrato : mats.AsfaltoDi(w.kind, w.name, out sotto);
            float alto = 0.056f - sotto;                       // come in OsmTownBuilder
            var mb = piano.Get(mats.Posato(m)); mb.posata = true;
            for (int i = 0; i + 3 < w.points.Count; i += 2)
            {
                Vector2 a = new Vector2(centro.x + w.points[i], centro.z + w.points[i + 1]), b = new Vector2(centro.x + w.points[i + 2], centro.z + w.points[i + 3]);
                float lungo = (b - a).magnitude;
                if (lungo < 0.01f) continue;
                Vector2 d = (b - a) / lungo, r = new Vector2(d.y, -d.x) * (w.width * 0.5f);
                int n = Mathf.CeilToInt(lungo / 1.5f);
                Vector3 P(int j, int l) { Vector2 p = Vector2.Lerp(a, b, j / (float)n) + r * l; return new Vector3(p.x, Rilievo.QuotaBassa(p.x, p.y) + alto, p.y); }
                for (int j = 0; j < n; j++)
                    for (int l = -1; l < 1; l++)
                    {
                        Faccia(mb, P(j, l), P(j + 1, l), P(j + 1, l + 1), P(j, l + 1), Vector3.up, 0f, 1f);
                        for (int k = mb.uvs.Count - 4; k < mb.uvs.Count; k++) mb.uvs[k] = new Vector2(mb.vertices[k].x, mb.vertices[k].z) * 0.1f;
                    }
            }
        }

        /// <summary>Ponte di pietra ad archi: sotto ci si passa. Il piano è il suolo del suo strato (<see cref="Suolo"/>).</summary>
        static void Ponte(Rilievo.Terrapieno t, MeshBatcher solid, SalentoMaterials mats, List<Mesh> nav)
        {
            if (!Fianchi(t, out var sin, out var des, out int sotto)) { Debug.LogWarning("[Salento] ponte sul fossato senza due fianchi: non costruito"); return; }
            if (sotto > 0 && Rilievo.Terrapieni[sotto - 1].genere == Rilievo.Terrapieno.Canale) { PontePiatto(t, sin, des, sotto, solid, mats, nav); return; }
            var muro = solid.Get(mats.Mura); muro.posata = true;
            var cordone = solid.Get(mats.MuraCordone); cordone.posata = true;
            var navm = new MeshBuilder();
            float lungo = ((sin.a - sin.da).magnitude + (des.a - des.da).magnitude) * 0.5f;
            const float Pila = 1.5f, Spalla = 0.7f;
            int archi = Mathf.Max(1, Mathf.RoundToInt(lungo / 7.5f));
            float luce = (lungo - 2f * Spalla - (archi - 1) * Pila) / archi;
            Vector2 asse = (sin.a - sin.da).normalized, fuoriSin = new Vector2(asse.y, -asse.x);
            if (Vector2.Dot(fuoriSin, sin.da - des.da) < 0f) fuoriSin = -fuoriSin;
            Punto S(bool sinistra, float x)
            {
                var l = sinistra ? sin : des;
                return new Punto { p = Vector2.Lerp(l.da, l.a, x / lungo), n = sinistra ? fuoriSin : -fuoriSin, s = x };
            }
            float Piano(Vector2 p) => t.Quota(p.x, p.y);
            float Terra(Vector2 p) => Rilievo.QuotaStrato(p.x, p.y, sotto);
            Vector3 V(Vector2 p, float y) => new Vector3(p.x, y, p.y);

            // il contorno di sotto, da un capo all'altro: pile fino a terra, archi in mezzo
            var profilo = new List<(float x, float y, bool terra)> { (0f, 0f, true) };
            for (int k = 0; k < archi; k++)
            {
                float x0 = Spalla + k * (luce + Pila), xm = x0 + luce * 0.5f;
                Vector2 m = (S(true, xm).p + S(false, xm).p) * 0.5f;
                float chiave = Piano(m) - 0.8f, sesto = Mathf.Min(luce * 0.5f, (chiave - Terra(m)) * 0.55f);
                profilo.Add((x0, 0f, true));
                const int Conci = 10;
                for (int j = 0; j <= Conci; j++)
                {
                    float a = Mathf.PI * j / Conci;
                    profilo.Add((xm - Mathf.Cos(a) * luce * 0.5f, chiave - sesto + Mathf.Sin(a) * sesto, false));
                }
                profilo.Add((x0 + luce, 0f, true));
                SuoloSotto(navm, sin, des, sotto, x0 / lungo, (x0 + luce) / lungo, 0.3f);
            }
            profilo.Add((lungo, 0f, true));
            for (int i = 0; i + 1 < profilo.Count; i++)
            {
                var (xa, ya, ta) = profilo[i]; var (xb, yb, tb) = profilo[i + 1];
                Punto la = S(true, xa), lb = S(true, xb), ra = S(false, xa), rb = S(false, xb);
                float Y(Punto q, float y, bool terra) => terra ? Terra(q.p) - 0.6f : y;
                if (xb - xa > 0.001f)
                    foreach (var (a, b) in new[] { (la, lb), (ra, rb) })
                        Muro(muro, V(a.p, Y(a, ya, ta)), V(a.p, Piano(a.p)), V(b.p, Piano(b.p)), V(b.p, Y(b, yb, tb)), new Vector3(a.n.x, 0f, a.n.y), xa, xb);
                if (ta && tb) continue;
                if (ta || tb)      // fianco della pila, da terra all'imposta
                {
                    float imposta = ta ? yb : ya;
                    Vector2 verso = ta ? asse : -asse;
                    Muro(muro, V(la.p, Y(la, 0f, true)), V(la.p, imposta), V(ra.p, imposta), V(ra.p, Y(ra, 0f, true)), new Vector3(verso.x, 0f, verso.y), 0f, (la.p - ra.p).magnitude);
                }
                else               // la volta, vista da sotto
                {
                    float xm = (xa + xb) * 0.5f;
                    Vector2 dentro = asse * (Mathf.Repeat(xm - Spalla, luce + Pila) < luce * 0.5f ? 0.3f : -0.3f);
                    Faccia(muro, V(la.p, ya), V(lb.p, yb), V(rb.p, yb), V(ra.p, ya), new Vector3(dentro.x, -1f, dentro.y), 0f, (la.p - ra.p).magnitude);
                }
            }
            int pezzi = Mathf.Max(1, Mathf.CeilToInt(lungo / Passo));
            foreach (bool sinistra in new[] { true, false })
            {
                Vector2 n = sinistra ? fuoriSin : -fuoriSin;
                Vector3 nf = new Vector3(n.x, 0f, n.y);
                for (int j = 0; j < pezzi; j++)
                {
                    Punto a = S(sinistra, lungo * j / pezzi), b = S(sinistra, lungo * (j + 1) / pezzi);
                    Toro(cordone, a, b, Piano(a.p), Piano(b.p), nf);
                    if (t.genere == Rilievo.Terrapieno.Ponte) Parapetti(muro, cordone, a, b, Piano(a.p), Piano(b.p), nf);
                }
                if (t.genere != Rilievo.Terrapieno.Ponte) continue;
                Punto da = S(sinistra, 0f), fine = S(sinistra, lungo);
                Tappo(Piano(da.p), da, -asse, muro);
                Tappo(Piano(fine.p), fine, asse, muro);
            }
            nav?.Add(navm.ToMesh("NavMesh sotto il ponte"));
        }

        /// <summary>Porta di città: un corpo di muro con un passaggio a volta fra due bocche.</summary>
        static void Arco(OsmArco r, Vector3 centro, MeshBatcher solid, SalentoMaterials mats)
        {
            if (r.sinistra.Count < 4 || r.destra.Count < 4) return;
            var muro = solid.Get(mats.Mura); muro.posata = true;
            var cordone = solid.Get(mats.MuraCordone); cordone.posata = true;
            Vector2 L(List<float> l, int i) => new Vector2(centro.x + l[i * 2], centro.z + l[i * 2 + 1]);
            Vector2 s0 = L(r.sinistra, 0), s1 = L(r.sinistra, 1), d0 = L(r.destra, 0), d1 = L(r.destra, 1);
            Vector2 lungo = ((d0 + d1) - (s0 + s1)).normalized;
            float terra = Mathf.Max(Rilievo.Quota((s0.x + s1.x) * 0.5f, (s0.y + s1.y) * 0.5f), Rilievo.Quota((d0.x + d1.x) * 0.5f, (d0.y + d1.y) * 0.5f));
            float chiave = terra + r.passaggio, sesto = r.luce * 0.5f, imposta = chiave - sesto, cima = r.alto + Parapetto;
            Vector3 V(Vector2 p, float y) => new Vector3(p.x, y, p.y);
            float Giu(Vector2 p) => Rilievo.Quota(p.x, p.y) - 0.5f;
            const int Conci = 12;
            // il profilo del passaggio visto da una bocca: x dal centro, y; da terra a terra
            var profilo = new List<(float x, float y)>();
            for (int j = 0; j <= Conci; j++) { float a = Mathf.PI * j / Conci; profilo.Add((-Mathf.Cos(a) * sesto, imposta + Mathf.Sin(a) * sesto)); }

            foreach (var (a, b, fuori) in new[] { (s0, s1, -lungo), (d0, d1, lungo) })
            {
                Vector2 m = (a + b) * 0.5f, t = (b - a).normalized;
                float mezzo = (b - a).magnitude * 0.5f;
                Vector3 nf = new Vector3(fuori.x, 0f, fuori.y);
                Vector2 P(float x) => m + t * x;
                // i due piedritti, poi il muro sopra la volta
                Muro(muro, V(a, Giu(a)), V(a, cima), V(P(-sesto), cima), V(P(-sesto), Giu(P(-sesto))), nf, 0f, mezzo - sesto);
                Muro(muro, V(P(sesto), Giu(P(sesto))), V(P(sesto), cima), V(b, cima), V(b, Giu(b)), nf, mezzo + sesto, mezzo * 2f);
                for (int j = 0; j < Conci; j++)
                {
                    var (xa, ya) = profilo[j]; var (xb, yb) = profilo[j + 1];
                    Muro(muro, V(P(xa), ya), V(P(xa), cima), V(P(xb), cima), V(P(xb), yb), nf, mezzo + xa, mezzo + xb);
                    // ghiera di conci chiari, appena in fuori
                    float k = (sesto + 0.38f) / sesto;
                    Vector2 o = fuori * 0.07f;
                    Vector3 ea = V(P(xa * k) + o, imposta + (ya - imposta) * k), eb = V(P(xb * k) + o, imposta + (yb - imposta) * k);
                    Faccia(cordone, V(P(xa) + o, ya), ea, eb, V(P(xb) + o, yb), nf, mezzo + xa, mezzo + xb);
                    Faccia(cordone, V(P(xa * k), ea.y), ea, eb, V(P(xb * k), eb.y), V(t * (xa + xb), 0.5f), mezzo + xa, mezzo + xb);
                    Faccia(cordone, V(P(xa), ya), V(P(xa) + o, ya), V(P(xb) + o, yb), V(P(xb), yb), V(-t * (xa + xb), -0.5f), mezzo + xa, mezzo + xb);
                }
                // cornice sotto il parapetto e parapetto
                Punto pa = new Punto { p = a, n = fuori, s = 0f }, pb = new Punto { p = b, n = fuori, s = mezzo * 2f };
                Toro(cordone, pa, pb, r.alto, r.alto, nf);
                Muro(muro, F(pa, -Spesso, r.alto - 0.1f), F(pa, -Spesso, cima), F(pb, -Spesso, cima), F(pb, -Spesso, r.alto - 0.1f), -nf, 0f, mezzo * 2f);
                Faccia(cordone, F(pa, 0.05f, cima), F(pa, -Spesso - 0.05f, cima), F(pb, -Spesso - 0.05f, cima), F(pb, 0.05f, cima), Vector3.up, 0f, mezzo * 2f);
                foreach (var (x, v) in new[] { (pa, -t), (pb, t) }) Tappo(r.alto, x, v, muro);
            }
            // dentro: fianchi e volta
            Vector2 ms = (s0 + s1) * 0.5f, md = (d0 + d1) * 0.5f, ts = (s1 - s0).normalized, td = (d1 - d0).normalized;
            float fondo = (md - ms).magnitude;
            for (int lato = -1; lato <= 1; lato += 2)
            {
                Vector2 a = ms + ts * (sesto * lato), b = md + td * (sesto * lato);
                Muro(muro, V(a, Giu(a)), V(a, imposta), V(b, imposta), V(b, Giu(b)), V(-ts * lato, 0f), 0f, fondo);
                Vector2 e = lato < 0 ? s0 : s1, f = lato < 0 ? d0 : d1;
                Muro(muro, V(e, Giu(e)), V(e, r.alto), V(f, r.alto), V(f, Giu(f)), V(ts * lato, 0f), 0f, fondo);
            }
            for (int j = 0; j < Conci; j++)
            {
                var (xa, ya) = profilo[j]; var (xb, yb) = profilo[j + 1];
                Faccia(muro, V(ms + ts * xa, ya), V(ms + ts * xb, yb), V(md + td * xb, yb), V(md + td * xa, ya), V(-ts * (xa + xb), -1f), 0f, fondo);
            }
            Faccia(solid.Get(mats.MuraPiano), V(s0, r.alto), V(s1, r.alto), V(d1, r.alto), V(d0, r.alto), Vector3.up, 0f, fondo);
            solid.Get(mats.MuraPiano).posata = true;
        }

        /// <summary>Rampa o scalinata piena, col parapetto dai due lati; dove gira, i lati si accorciano o si allungano di mezza larghezza.</summary>
        static void Rampa(OsmRampa r, Vector3 centro, MeshBatcher solid, SalentoMaterials mats, List<Mesh> nav)
        {
            var asse = new List<Vector3>();
            for (int i = 0; i + 2 < r.punti.Count; i += 3) asse.Add(new Vector3(centro.x + r.punti[i], r.punti[i + 2], centro.z + r.punti[i + 1]));
            if (asse.Count < 2) return;
            float m = r.largo * 0.5f;
            const float Muretto = 0.25f;
            var muro = solid.Get(mats.Mura); muro.posata = true;
            var piano = solid.Get(mats.MuraPiano); piano.posata = true;
            var cordone = solid.Get(mats.MuraCordone); cordone.posata = true;
            var navm = new MeshBuilder();
            float s = 0f;
            for (int i = 0; i + 1 < asse.Count; i++)
            {
                Vector3 a = asse[i], b = asse[i + 1], d = b - a;
                d.y = 0f;
                float lungo = d.magnitude;
                d /= lungo;
                Vector3 destra = new Vector3(d.z, 0f, -d.x);
                float Gira(int j) => j <= 0 || j >= asse.Count - 1 ? 0f
                    : Mathf.Sign(Vector3.Dot(Vector3.Cross(asse[j] - asse[j - 1], asse[j + 1] - asse[j]), Vector3.up));   // +1 = a destra
                // di quanto si allungano (fuori) e si accorciano (dentro) i bordi all'angolo: mezza larghezza se la curva è a 90 gradi
                float Angolo(int j)
                {
                    if (j <= 0 || j >= asse.Count - 1) return 0f;
                    Vector3 p = asse[j] - asse[j - 1], q = asse[j + 1] - asse[j];
                    p.y = q.y = 0f;
                    return m * Mathf.Min(1f, Mathf.Tan(Vector3.Angle(p, q) * 0.5f * Mathf.Deg2Rad));
                }
                float qui = Angolo(i), dopo = Angolo(i + 1);
                bool primo = i == 0, ultimo = i == asse.Count - 2;
                Vector3 P(float u, float o, float su)
                {
                    float k = Mathf.Clamp01(u / lungo);
                    Vector3 p = a + d * u + destra * o;
                    p.y = Mathf.Lerp(a.y, b.y, k) + su;
                    return p;
                }
                // un gradino ogni 17 centimetri circa, dal pianerottolo di qua a quello di là
                void Gradini()
                {
                    int n = Mathf.Max(1, Mathf.RoundToInt(Mathf.Abs(b.y - a.y) / 0.17f));
                    bool sale = b.y > a.y;
                    float passo = lungo / n, alzata = (b.y - a.y) / n;
                    Vector3 Q(float u, float o, float y) { Vector3 p = a + d * u + destra * o; p.y = y + 0.02f; return p; }
                    for (int j = 0; j < n; j++)
                    {
                        float x0 = j * passo, x1 = x0 + passo, y = a.y + alzata * (sale ? j + 1 : j), x = sale ? x0 : x1;
                        float giu = Mathf.Min(y, y - alzata * (sale ? 1f : -1f));
                        Faccia(piano, Q(x0, -m, y), Q(x1, -m, y), Q(x1, m, y), Q(x0, m, y), Vector3.up, 0f, r.largo, 0.12f);
                        Muro(muro, Q(x, -m, giu), Q(x, -m, y), Q(x, m, y), Q(x, m, giu), sale ? -d : d, 0f, r.largo);
                    }
                }
                // testate: dove la rampa comincia o finisce più in alto del terreno (contro un altro pezzo restano nascoste)
                for (int capo = 0; capo < 2; capo++)
                {
                    if (capo == 0 ? !primo : !ultimo) continue;
                    float x = capo == 0 ? 0f : lungo;
                    Vector3 p = P(x, -m, 0f), q = P(x, m, 0f), g = p, h = q;
                    g.y = Rilievo.QuotaBassa(p.x, p.z); h.y = Rilievo.QuotaBassa(q.x, q.z);
                    if (p.y - Mathf.Min(g.y, h.y) < 0.3f) continue;
                    g.y = Mathf.Min(g.y, p.y) - 0.5f; h.y = Mathf.Min(h.y, q.y) - 0.5f;
                    Muro(muro, g, p, q, h, capo == 0 ? -d : d, 0f, r.largo);
                }
                // piano: arriva fino al bordo del pezzo dopo (il pianerottolo è in piano)
                float u0 = -qui, u1 = lungo + dopo;
                foreach (var (c0, c1) in new[] { (u0, 0f), (0f, lungo), (lungo, u1) })
                {
                    if (c1 - c0 < 0.01f) continue;
                    if (r.gradini && c0 == 0f && c1 == lungo && Mathf.Abs(b.y - a.y) > 0.05f * lungo) Gradini();
                    else Faccia(piano, P(c0, -m, 0.02f), P(c1, -m, 0.02f), P(c1, m, 0.02f), P(c0, m, 0.02f), Vector3.up, 0f, r.largo, 0.12f);
                    Faccia(navm, P(c0, -m, 0.02f), P(c1, -m, 0.02f), P(c1, m, 0.02f), P(c0, m, 0.02f), Vector3.up, 0f, r.largo);
                }
                for (int lato = -1; lato <= 1; lato += 2)
                {
                    if (r.senza == 2 || lato == r.senza) continue;             // di qua c'è già il muro del lungomare
                    float v0 = Gira(i) == lato ? qui : -qui, v1 = Gira(i + 1) == lato ? lungo - dopo : lungo + dopo;
                    int pezzi = Mathf.Max(1, Mathf.CeilToInt((v1 - v0) / 4f));
                    Vector3 fuori = destra * lato;
                    float o = m * lato, oi = (m - Muretto) * lato;
                    float Piede(float u) { Vector3 p = P(u, o, 0f); return Mathf.Min(Rilievo.QuotaBassa(p.x, p.z), p.y) - 0.5f; }
                    Vector3 Giu(float u) { Vector3 p = P(u, o, 0f); p.y = Piede(u); return p; }
                    for (int j = 0; j < pezzi; j++)
                    {
                        float x0 = Mathf.Lerp(v0, v1, j / (float)pezzi), x1 = Mathf.Lerp(v0, v1, (j + 1) / (float)pezzi);
                        Muro(muro, Giu(x0), P(x0, o, 0.95f), P(x1, o, 0.95f), Giu(x1), fuori, s + x0, s + x1);
                        Muro(muro, P(x0, oi, 0f), P(x0, oi, 0.95f), P(x1, oi, 0.95f), P(x1, oi, 0f), -fuori, s + x0, s + x1);
                        Faccia(cordone, P(x0, oi - 0.04f * lato, 0.95f), P(x0, o + 0.04f * lato, 0.95f), P(x1, o + 0.04f * lato, 0.95f), P(x1, oi - 0.04f * lato, 0.95f), Vector3.up, s + x0, s + x1);
                    }
                    if (primo || ultimo)
                    {
                        float x = ultimo ? v1 : v0;
                        Muro(muro, P(x, oi, 0f), P(x, oi, 0.95f), P(x, o, 0.95f), P(x, o, 0f), ultimo ? d : -d, 0f, Muretto);
                    }
                }
                s += lungo;
            }
            nav?.Add(navm.ToMesh("NavMesh rampa"));
        }

        /// <summary>Quadrilatero a-b-c-d (a e d in basso) girato verso la direzione data. Texture in metri: di lato lungo il
        /// muro, in su la quota vera, così i corsi di pietra restano orizzontali.</summary>
        static void Faccia(MeshBuilder mb, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 verso, float s0, float s1, float scala = 1f / MetriTex)
        {
            Vector3 n = Vector3.Cross(b - a, c - a) + Vector3.Cross(c - a, d - a);
            if (n.sqrMagnitude < 1e-8f) return;
            bool gira = Vector3.Dot(n, verso) < 0f;
            n = gira ? -n.normalized : n.normalized;
            bool piana = Mathf.Abs(n.y) > 0.7f;
            int o = mb.vertices.Count;
            mb.vertices.Add(a); mb.vertices.Add(b); mb.vertices.Add(c); mb.vertices.Add(d);
            for (int i = 0; i < 4; i++) mb.normals.Add(n);
            float V(Vector3 p, bool su) => piana ? (su ? (b - a).magnitude * scala : 0f) : p.y * scala;
            mb.uvs.Add(new Vector2(s0 * scala, V(a, false))); mb.uvs.Add(new Vector2(s0 * scala, V(b, true)));
            mb.uvs.Add(new Vector2(s1 * scala, V(c, true))); mb.uvs.Add(new Vector2(s1 * scala, V(d, false)));
            if (gira) { mb.triangles.Add(o); mb.triangles.Add(o + 2); mb.triangles.Add(o + 1); mb.triangles.Add(o); mb.triangles.Add(o + 3); mb.triangles.Add(o + 2); }
            else { mb.triangles.Add(o); mb.triangles.Add(o + 1); mb.triangles.Add(o + 2); mb.triangles.Add(o); mb.triangles.Add(o + 2); mb.triangles.Add(o + 3); }
        }
    }
}
