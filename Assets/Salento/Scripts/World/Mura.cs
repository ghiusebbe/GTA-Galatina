using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Mura di una città su un pianoro (Gallipoli vecchia): il muro a scarpa fra la parte bassa e il pianoro, il cordone, il
    /// parapetto e le rampe che scendono. Il giro e le due quote stanno in Rilievo.Terrapieni (Tools/terrapieni.py).
    /// Qui la geometria nasce già alla quota vera: i materiali Mura* li usa solo questa classe.
    /// </summary>
    public static class Mura
    {
        const float Parapetto = 1.0f, Spesso = 0.5f, Passo = 3f, MetriTex = 4f;

        struct Punto { public Vector2 p, n; public float s; }

        /// <summary>Il pianoro del paese, se ne ha uno.</summary>
        public static Rilievo.Terrapieno Di(Vector3 centro)
        {
            foreach (var t in Rilievo.Terrapieni)
                if ((t.riquadro.center - new Vector2(centro.x, centro.z)).magnitude < 900f) return t;
            return null;
        }

        /// <summary>Il suolo del pianoro fino al filo delle mura, già alla sua quota.</summary>
        public static MeshBuilder Suolo(Rilievo.Terrapieno t)
        {
            var mb = Celle(t);
            Rilievo.Posa(mb, true);
            Tieni(mb, t, true);
            return mb;
        }

        /// <summary>Le celle del rilievo attorno al pianoro, in piano.</summary>
        public static MeshBuilder Celle(Rilievo.Terrapieno t)
        {
            var mb = new MeshBuilder();
            float c = Rilievo.Cella;
            for (int iz = Mathf.FloorToInt((t.riquadro.yMin - Rilievo.Z0) / c); Rilievo.Z0 + iz * c < t.riquadro.yMax; iz++)
                for (int ix = Mathf.FloorToInt((t.riquadro.xMin - Rilievo.X0) / c); Rilievo.X0 + ix * c < t.riquadro.xMax; ix++)
                {
                    float x = Rilievo.X0 + ix * c, z = Rilievo.Z0 + iz * c;
                    mb.AddQuad(new Vector3(x, 0.004f, z), new Vector3(x, 0.004f, z + c), new Vector3(x + c, 0.004f, z + c), new Vector3(x + c, 0.004f, z));
                }
            return mb;
        }

        /// <summary>Tiene solo i triangoli dentro (o fuori) il giro. Dopo Rilievo.Posa, che li ha già tagliati lungo il muro.</summary>
        public static void Tieni(MeshBuilder mb, Rilievo.Terrapieno t, bool dentro)
        {
            var tri = mb.triangles;
            int w = 0;
            for (int i = 0; i < tri.Count; i += 3)
            {
                Vector3 g = (mb.vertices[tri[i]] + mb.vertices[tri[i + 1]] + mb.vertices[tri[i + 2]]) / 3f;
                if (t.Dentro(g.x, g.z) != dentro) continue;
                int a = tri[i], b = tri[i + 1], c = tri[i + 2];
                tri[w++] = a; tri[w++] = b; tri[w++] = c;
            }
            tri.RemoveRange(w, tri.Count - w);
        }

        public static System.Collections.IEnumerator Costruisci(Rilievo.Terrapieno t, OsmTownData data, Vector3 centro, MeshBatcher solid,
            SalentoMaterials mats, List<Mesh> nav)
        {
            var g = t.giro;
            int n = g.Length;
            float area = 0f;
            for (int i = 0; i < n; i++) { Vector2 a = g[i], b = g[(i + 1) % n]; area += a.x * b.y - b.x * a.y; }
            float verso = area > 0f ? 1f : -1f;
            Vector2 Fuori(int i) { Vector2 d = (g[(i + 1) % n] - g[i % n]).normalized; return new Vector2(d.y, -d.x) * verso; }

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
                Tratto(t, st, f, tipo == Rilievo.Terrapieno.Varco,
                    t.lati[prima] != tipo, t.lati[dopo] != tipo, solid, mats);
                if (k % 24 == 23) yield return null;
            }

            if (data.rampe != null)
                foreach (var r in data.rampe) Rampa(r, centro, solid, mats, nav);
        }

        /// <summary>Normale all'angolo fra due lati, allungata perché le facce si incontrino (al massimo una volta e mezza).</summary>
        static Vector2 Spigolo(Vector2 a, Vector2 b)
        {
            Vector2 m = a + b;
            return m.sqrMagnitude < 0.05f ? b : m / Mathf.Max(m.sqrMagnitude * 0.5f, 0.67f);
        }

        static void Tratto(Rilievo.Terrapieno t, Punto[] st, Vector2 fuori, bool varco, bool tappoDa, bool tappoA, MeshBatcher solid, SalentoMaterials mats)
        {
            var muro = solid.Get(mats.Mura); muro.posata = true;
            var cordone = solid.Get(mats.MuraCordone); cordone.posata = true;
            Vector3 F(Punto x, float o, float y) => new Vector3(x.p.x + x.n.x * o, y, x.p.y + x.n.y * o);
            Vector3 nf = new Vector3(fuori.x, 0f, fuori.y);
            for (int j = 0; j + 1 < st.Length; j++)
            {
                Punto a = st[j], b = st[j + 1];
                Vector2 fa = a.p + a.n * 1.2f, fb = b.p + b.n * 1.2f;
                float qa = t.Quota(a.p.x, a.p.y), qb = t.Quota(b.p.x, b.p.y);
                float ba = Rilievo.QuotaBassa(fa.x, fa.y), bb = Rilievo.QuotaBassa(fb.x, fb.y);
                float pa = ba < 0.05f ? -1.4f : ba - 0.6f, pb = bb < 0.05f ? -1.4f : bb - 0.6f;       // piede: a riva scende sott'acqua
                // la scarpa sale per due terzi e rientra di dieci centimetri al metro
                float ha = Mathf.Max(0f, qa - ba) * 0.66f, hb = Mathf.Max(0f, qb - bb) * 0.66f;
                Faccia(muro, F(a, ha * 0.10f, pa), F(a, 0f, ba + ha), F(b, 0f, bb + hb), F(b, hb * 0.10f, pb), nf, a.s, b.s);
                Faccia(muro, F(a, 0f, ba + ha), F(a, 0f, qa), F(b, 0f, qb), F(b, 0f, bb + hb), nf, a.s, b.s);
                if (varco) continue;
                Faccia(muro, F(a, 0f, qa), F(a, 0f, qa + Parapetto), F(b, 0f, qb + Parapetto), F(b, 0f, qb), nf, a.s, b.s);
                Faccia(muro, F(a, -Spesso, qa - 0.3f), F(a, -Spesso, qa + Parapetto), F(b, -Spesso, qb + Parapetto), F(b, -Spesso, qb - 0.3f), -nf, a.s, b.s);
                Faccia(cordone, F(a, 0.05f, qa + Parapetto), F(a, -Spesso - 0.05f, qa + Parapetto), F(b, -Spesso - 0.05f, qb + Parapetto), F(b, 0.05f, qb + Parapetto), Vector3.up, a.s, b.s);
                if (qa - ba < 1.5f && qb - bb < 1.5f) continue;
                // cordone: tre facce che fanno un mezzo tondo all'altezza della strada
                Faccia(cordone, F(a, 0f, qa - 0.22f), F(a, 0.16f, qa - 0.12f), F(b, 0.16f, qb - 0.12f), F(b, 0f, qb - 0.22f), nf + Vector3.down, a.s, b.s);
                Faccia(cordone, F(a, 0.16f, qa - 0.12f), F(a, 0.16f, qa + 0.04f), F(b, 0.16f, qb + 0.04f), F(b, 0.16f, qb - 0.12f), nf, a.s, b.s);
                Faccia(cordone, F(a, 0.16f, qa + 0.04f), F(a, 0f, qa + 0.14f), F(b, 0f, qb + 0.14f), F(b, 0.16f, qb + 0.04f), nf + Vector3.up, a.s, b.s);
            }
            if (varco) return;
            if (tappoDa) Tappo(t, st[0], st[0].p - st[st.Length - 1].p, muro);
            if (tappoA) Tappo(t, st[st.Length - 1], st[st.Length - 1].p - st[0].p, muro);
        }

        /// <summary>Chiude il parapetto dove finisce (a una porta o a un varco).</summary>
        static void Tappo(Rilievo.Terrapieno t, Punto x, Vector2 verso, MeshBuilder mb)
        {
            float q = t.Quota(x.p.x, x.p.y);
            Vector3 F(float o, float y) => new Vector3(x.p.x + x.n.x * o, y, x.p.y + x.n.y * o);
            Faccia(mb, F(0f, q - 0.5f), F(0f, q + Parapetto), F(-Spesso, q + Parapetto), F(-Spesso, q - 0.5f), new Vector3(verso.x, 0f, verso.y), 0f, Spesso);
        }

        /// <summary>Rampa piena, col parapetto dai due lati; dove gira, i lati si accorciano o si allungano di mezza larghezza.</summary>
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
                bool primo = i == 0, ultimo = i == asse.Count - 2;
                Vector3 P(float u, float o, float su)
                {
                    float k = Mathf.Clamp01(u / lungo);
                    Vector3 p = a + d * u + destra * o;
                    p.y = Mathf.Lerp(a.y, b.y, k) + su;
                    return p;
                }
                // piano: arriva fino al bordo del pezzo dopo (il pianerottolo è in piano)
                float u0 = primo ? 0f : -m, u1 = ultimo ? lungo : lungo + m;
                foreach (var (c0, c1) in new[] { (u0, 0f), (0f, lungo), (lungo, u1) })
                {
                    if (c1 - c0 < 0.01f) continue;
                    Faccia(piano, P(c0, -m, 0.02f), P(c1, -m, 0.02f), P(c1, m, 0.02f), P(c0, m, 0.02f), Vector3.up, 0f, r.largo, 0.12f);
                    Faccia(navm, P(c0, -m, 0.02f), P(c1, -m, 0.02f), P(c1, m, 0.02f), P(c0, m, 0.02f), Vector3.up, 0f, r.largo);
                }
                for (int lato = -1; lato <= 1; lato += 2)
                {
                    float v0 = primo ? 0f : Gira(i) == lato ? m : -m, v1 = ultimo ? lungo : Gira(i + 1) == lato ? lungo - m : lungo + m;
                    int pezzi = Mathf.Max(1, Mathf.CeilToInt((v1 - v0) / 4f));
                    Vector3 fuori = destra * lato;
                    float o = m * lato, oi = (m - Muretto) * lato;
                    float Piede(float u) { Vector3 p = P(u, o, 0f); return Mathf.Min(Rilievo.QuotaBassa(p.x, p.z), p.y) - 0.5f; }
                    Vector3 Giu(float u) { Vector3 p = P(u, o, 0f); p.y = Piede(u); return p; }
                    for (int j = 0; j < pezzi; j++)
                    {
                        float x0 = Mathf.Lerp(v0, v1, j / (float)pezzi), x1 = Mathf.Lerp(v0, v1, (j + 1) / (float)pezzi);
                        Faccia(muro, Giu(x0), P(x0, o, 0.95f), P(x1, o, 0.95f), Giu(x1), fuori, s + x0, s + x1);
                        Faccia(muro, P(x0, oi, 0f), P(x0, oi, 0.95f), P(x1, oi, 0.95f), P(x1, oi, 0f), -fuori, s + x0, s + x1);
                        Faccia(cordone, P(x0, oi - 0.04f * lato, 0.95f), P(x0, o + 0.04f * lato, 0.95f), P(x1, o + 0.04f * lato, 0.95f), P(x1, oi - 0.04f * lato, 0.95f), Vector3.up, s + x0, s + x1);
                    }
                    if (primo || ultimo)
                    {
                        float x = ultimo ? v1 : v0;
                        Faccia(muro, P(x, oi, 0f), P(x, oi, 0.95f), P(x, o, 0.95f), P(x, o, 0f), ultimo ? d : -d, 0f, Muretto);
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
