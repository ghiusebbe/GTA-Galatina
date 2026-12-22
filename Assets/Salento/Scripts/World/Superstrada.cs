using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Superstrade a due carreggiate (SS101, SS16, SS274): corsie, spartitraffico, guard-rail solidi, cavalcavia delle
    /// strade che le incrociano, cartelli blu agli svincoli. Il tracciato, le rampe e i punti dei cavalcavia arrivano
    /// già fatti da strade.json (Tools/genera_minimappa.py). Qui si lavora in piano: la quota la mette il rilievo.
    /// </summary>
    public static class Superstrada
    {
        /// <summary>Asse di ogni carreggiata dal centro della strada, e la sua larghezza (due corsie da 3,6 m).</summary>
        public const float Asse = 5f, Corsie = 7.2f;
        const float Altezza = 6f, Soletta = 0.7f, Rampa = 100f, Passo = 12f;

        internal struct Sezione { public Vector3 c, r, avanti; public float s; }

        public static float Lunga(List<Vector3> line)
        {
            float t = 0f;
            for (int i = 1; i < line.Count; i++) t += Vector3.Distance(line[i - 1], line[i]);
            return t;
        }

        static Sezione Punto(List<Vector3> line, float s)
        {
            var o = new Sezione { s = s };
            for (int i = 1; i < line.Count; i++)
            {
                float L = Vector3.Distance(line[i - 1], line[i]);
                if (s > L && i < line.Count - 1) { s -= L; continue; }
                Vector3 d = (line[i] - line[i - 1]) / Mathf.Max(L, 0.001f);
                o.c = line[i - 1] + d * s; o.avanti = d; o.r = Vector3.Cross(Vector3.up, d);
                break;
            }
            return o;
        }

        /// <summary>Sezioni lungo la linea: una ogni 'passo' metri circa, e una su ogni vertice (con la bisettrice).</summary>
        static List<Sezione> Sezioni(List<Vector3> line, float passo)
        {
            var o = new List<Sezione>();
            float s = 0f;
            for (int i = 0; i < line.Count; i++)
            {
                Vector3 prima = i > 0 ? (line[i] - line[i - 1]).normalized : Vector3.zero, dopo = i < line.Count - 1 ? (line[i + 1] - line[i]).normalized : Vector3.zero;
                Vector3 d = (prima + dopo).normalized;
                o.Add(new Sezione { c = line[i], avanti = d, r = Vector3.Cross(Vector3.up, d), s = s });
                if (i == line.Count - 1) break;
                float L = Vector3.Distance(line[i], line[i + 1]);
                int n = Mathf.CeilToInt(L / passo);
                for (int k = 1; k < n; k++)
                    o.Add(new Sezione { c = Vector3.Lerp(line[i], line[i + 1], k / (float)n), avanti = dopo, r = Vector3.Cross(Vector3.up, dopo), s = s + L * k / n });
                s += L;
            }
            return o;
        }

        /// <summary>La linea spostata di lato (a destra se positivo).</summary>
        public static List<Vector3> Accanto(List<Vector3> line, float lato) => Sezioni(line, 100f).ConvertAll(z => z.c + z.r * lato);

        /// <summary>Quad rivolto dalla parte di 'fuori', qualunque sia l'ordine dei vertici.</summary>
        internal static void Faccia(MeshBuilder b, Vector3 p, Vector3 q, Vector3 r, Vector3 s, Vector3 fuori)
        {
            if (Vector3.Dot(Vector3.Cross(q - p, s - p), fuori) < 0f) b.AddQuad(s, r, q, p); else b.AddQuad(p, q, r, s);
        }

        static bool Vicino(Vector3 p, List<(List<Vector3> line, float mezza)> vie)
        {
            var q = new Vector2(p.x, p.z);
            foreach (var v in vie)
                for (int i = 1; i < v.line.Count; i++)
                {
                    var a = new Vector2(v.line[i - 1].x, v.line[i - 1].z); var b = new Vector2(v.line[i].x, v.line[i].z);
                    if ((PolygonUtil.ClosestPointOnSegment(a, b, q) - q).sqrMagnitude < v.mezza * v.mezza) return true;
                }
            return false;
        }

        /// <summary>Segnaletica, spartitraffico e guard-rail. In 'urto' va la parete invisibile che ferma le auto: la lama vera è
        /// bassa (0,78 m) e la scocca, che parte da 0,42 m, la scavalcava già a 30 gradi. 'aperture': strade e rampe che si attaccano a raso.</summary>
        public static void Carreggiate(MeshBatcher piano, MeshBatcher urto, SalentoMaterials m, List<Vector3> line, float larga,
            List<(List<Vector3> line, float mezza)> aperture)
        {
            var vicine = new List<(List<Vector3> line, float mezza)>();
            foreach (var a in aperture) vicine.Add((a.line, a.mezza + 0.2f));
            System.Func<Vector3, bool> aperto = p => Vicino(p, vicine);
            var vernice = piano.Get(m.Faro);
            for (int lato = -1; lato <= 1; lato += 2)
            {
                vernice.AddDashes(line, lato * Asse, 0.15f, 0.046f, 4.5f, 7.5f);
                vernice.AddDashes(line, lato * 1.25f, 0.15f, 0.046f, 1f, 0f);
                vernice.AddDashes(line, lato * (larga * 0.5f - 0.35f), 0.15f, 0.046f, Passo, 0.05f, aperto);
            }
            piano.Get(m.Pietrisco).AddRibbon(line, 1.9f, 0.05f, true);

            var sez = Sezioni(line, Passo);
            var zinco = m.Get("guardrail", new Color32(168, 174, 178, 255), 0.35f);
            foreach (float lato in new[] { -(larga * 0.5f + 0.45f), 0f, larga * 0.5f + 0.45f })
                for (int i = 1; i < sez.Count; i++)
                {
                    Vector3 a = sez[i - 1].c + sez[i - 1].r * lato, b = sez[i].c + sez[i].r * lato;
                    if (aperto(a) || aperto(b) || aperto((a + b) * 0.5f)) continue;
                    Nastro(piano.Get(zinco), a, b, sez[i].r);
                    Urto(urto.Get(zinco), a, b, sez[i].r);
                }
        }

        static void Urto(MeshBuilder urto, Vector3 a, Vector3 b, Vector3 r)
        {
            Vector3 alto = Vector3.up * 1.2f, sotto = Vector3.up * -0.2f;
            for (int l = -1; l <= 1; l += 2)
            {
                Vector3 f = r * (0.09f * l);
                Faccia(urto, a + f + sotto, a + f + alto, b + f + alto, b + f + sotto, f);
            }
        }

        /// <summary>Guard-rail su un lato di una strada normale, da 'da' ad 'a' metri (strade.json, "bordi"): ai capi la lama
        /// scende e si pianta a terra. 'lato' = metri dall'asse, positivi a destra.</summary>
        public static void GuardRail(MeshBatcher piano, MeshBatcher urto, SalentoMaterials m, List<Vector3> line, float lato, float da, float a)
        {
            const float Capo = 4f;
            if (a - da < Capo * 2f + 1f) return;
            var zinco = m.Get("guardrail", new Color32(168, 174, 178, 255), 0.35f);
            Vector3 L(Sezione z) => z.c + z.r * lato;
            var sez = Tratto(line, da + Capo, a - Capo, 4f);
            for (int i = 1; i < sez.Count; i++)
            {
                Nastro(piano.Get(zinco), L(sez[i - 1]), L(sez[i]), sez[i].r);
                Urto(urto.Get(zinco), L(sez[i - 1]), L(sez[i]), sez[i].r);
            }
            Vector3 giu = Vector3.down * 0.8f;
            Sezione p = Punto(line, da), q = Punto(line, a);
            Nastro(piano.Get(zinco), L(p) + giu, L(sez[0]), sez[0].r);
            Nastro(piano.Get(zinco), L(sez[sez.Count - 1]), L(q) + giu, q.r);
        }

        /// <summary>Un tratto di guard-rail: la lama a onda (due falde per lato), il bordo in cima e un paletto.</summary>
        static void Nastro(MeshBuilder b, Vector3 p, Vector3 q, Vector3 r)
        {
            Vector3 su = Vector3.up;
            for (int l = -1; l <= 1; l += 2)
            {
                Vector3 f = r * (0.09f * l), g = r * (0.03f * l);
                Faccia(b, p + g + su * 0.44f, p + f + su * 0.60f, q + f + su * 0.60f, q + g + su * 0.44f, r * l);
                Faccia(b, p + f + su * 0.60f, p + g + su * 0.78f, q + g + su * 0.78f, q + f + su * 0.60f, r * l);
            }
            Vector3 h = r * 0.03f + su * 0.78f, k = r * -0.03f + su * 0.78f;
            Faccia(b, p + h, p + k, q + k, q + h, su);
            Vector3 d = (q - p).normalized * 0.06f;
            for (int l = -1; l <= 1; l += 2) Faccia(b, p - d, p + d, p + d + su * 0.44f, p - d + su * 0.44f, r * l);
        }

        /// <summary>Imbuto d'asfalto fra la strada normale che esce dal paese e le due carreggiate.</summary>
        public static void Imbuto(MeshBuilder asfalto, List<Vector3> raccordo, bool dallaFine, float stretta, float larga)
        {
            float tot = Lunga(raccordo);
            for (int i = 0; i < 10; i++)
            {
                var a = Punto(raccordo, dallaFine ? tot - i * 4f : i * 4f); var b = Punto(raccordo, dallaFine ? tot - (i + 1) * 4f : (i + 1) * 4f);
                float ha = Mathf.Lerp(larga, stretta, i / 10f) * 0.5f, hb = Mathf.Lerp(larga, stretta, (i + 1) / 10f) * 0.5f;
                Vector3 y = Vector3.up * 0.04f;
                Faccia(asfalto, a.c - a.r * ha + y, b.c - b.r * hb + y, b.c + b.r * hb + y, a.c + a.r * ha + y, Vector3.up);
            }
        }

        /// <summary>Quanto è lunga la salita di un ponte a s metri dall'inizio della strada (meno se la strada finisce prima).</summary>
        public static float Salita(float tot, float s, float mezza) => Mathf.Min(Rampa, Mathf.Min(s, tot - s) - mezza - 2f);

        /// <summary>I pezzi di strada a terra, senza i ponti.</summary>
        public static List<List<Vector3>> SenzaPonti(List<Vector3> line, List<float> ponti)
        {
            var o = new List<List<Vector3>>();
            float tot = Lunga(line), da = 0f;
            var tagli = new List<(float a, float b)>();
            for (int i = 0; i + 1 < ponti.Count; i += 2) { float l = ponti[i + 1] + Salita(tot, ponti[i], ponti[i + 1]); tagli.Add((ponti[i] - l, ponti[i] + l)); }
            tagli.Sort((x, y) => x.a.CompareTo(y.a));
            tagli.Add((tot, tot));
            foreach (var t in tagli)
            {
                if (t.a - da > 0.5f) o.Add(Tratto(line, da, t.a, 1e6f).ConvertAll(z => z.c));
                da = t.b;
            }
            return o;
        }

        internal static List<Sezione> Tratto(List<Vector3> line, float da, float a, float passo)
        {
            var o = new List<Sezione> { Punto(line, da) };
            foreach (var z in Sezioni(line, passo)) if (z.s > da + 0.3f && z.s < a - 0.3f) o.Add(z);
            o.Add(Punto(line, a));
            return o;
        }

        /// <summary>Cavalcavia: la strada sale su un terrapieno fra due muri, passa sopra la superstrada (o la ferrovia) e riscende.
        /// 'doppia': è la superstrada a salire, con le sue corsie e il muretto in mezzo; 'pilastro': fra le due carreggiate di sotto.</summary>
        public static void Ponte(MeshBatcher solido, MeshBatcher piano, SalentoMaterials m, List<Vector3> line, float s, float mezza, float larga, bool doppia = false, bool pilastro = true)
        {
            float sal = Salita(Lunga(line), s, mezza);
            var sez = Tratto(line, s - mezza - sal, s - mezza, 4f);
            int luce0 = sez.Count - 1;
            var arco = Tratto(line, s - mezza, s + mezza, 4f); sez.AddRange(arco.GetRange(1, arco.Count - 1));
            int luce1 = sez.Count - 1;
            var giu = Tratto(line, s + mezza, s + mezza + sal, 4f); sez.AddRange(giu.GetRange(1, giu.Count - 1));

            float Quota(int i)
            {
                float k = Mathf.Clamp01((sal + mezza - Mathf.Abs(sez[i].s - s)) / sal);
                return 0.04f + Altezza * k * k * (3f - 2f * k);
            }
            var cemento = solido.Get(m.Cordolo);
            var asfalto = solido.Get(m.Asfalto);
            var vernice = piano.Get(m.Faro);
            float hw = larga * 0.5f;
            for (int i = 0; i + 1 < sez.Count; i++)
            {
                var a = sez[i]; var b = sez[i + 1];
                float ya = Quota(i), yb = Quota(i + 1);
                bool luce = i >= luce0 && i < luce1;
                System.Func<float, float, Vector3> A = (l, y) => a.c + a.r * l + Vector3.up * y, B = (l, y) => b.c + b.r * l + Vector3.up * y;
                Faccia(asfalto, A(-hw, ya), B(-hw, yb), B(hw, yb), A(hw, ya), Vector3.up);
                for (int l = -1; l <= 1; l += 2)
                {
                    float pa = ya + 0.95f * Mathf.Clamp01(ya), pb = yb + 0.95f * Mathf.Clamp01(yb), e = (hw + 0.3f) * l, n = hw * l;
                    Faccia(cemento, A(n, ya), A(n, pa), B(n, pb), B(n, yb), -a.r * l);
                    Faccia(cemento, A(n, pa), A(e, pa), B(e, pb), B(n, pb), Vector3.up);
                    Faccia(cemento, A(e, luce ? ya - Soletta : -0.3f), A(e, pa), B(e, pb), B(e, luce ? yb - Soletta : -0.3f), a.r * l);
                    float v = (hw - 0.35f) * l;
                    Faccia(vernice, A(v - 0.08f, ya + 0.012f), B(v - 0.08f, yb + 0.012f), B(v + 0.08f, yb + 0.012f), A(v + 0.08f, ya + 0.012f), Vector3.up);
                    if (!doppia) continue;
                    Faccia(vernice, A(1.17f * l, ya + 0.012f), B(1.17f * l, yb + 0.012f), B(1.33f * l, yb + 0.012f), A(1.33f * l, ya + 0.012f), Vector3.up);
                    if (i % 3 == 0) Faccia(vernice, A(Asse * l - 0.08f, ya + 0.012f), B(Asse * l - 0.08f, yb + 0.012f), B(Asse * l + 0.08f, yb + 0.012f), A(Asse * l + 0.08f, ya + 0.012f), Vector3.up);
                    Faccia(cemento, A(0.3f * l, ya), A(0.12f * l, ya + 0.8f), B(0.12f * l, yb + 0.8f), B(0.3f * l, yb), a.r * l);
                }
                if (doppia) Faccia(cemento, A(-0.12f, ya + 0.8f), B(-0.12f, yb + 0.8f), B(0.12f, yb + 0.8f), A(0.12f, ya + 0.8f), Vector3.up);
                else if (i % 3 == 0) Faccia(vernice, A(-0.08f, ya + 0.012f), B(-0.08f, yb + 0.012f), B(0.08f, yb + 0.012f), A(0.08f, ya + 0.012f), Vector3.up);
                if (luce) Faccia(cemento, A(-hw - 0.3f, ya - Soletta), B(-hw - 0.3f, yb - Soletta), B(hw + 0.3f, yb - Soletta), A(hw + 0.3f, ya - Soletta), Vector3.down);
            }
            // spalle (i muri sotto i due capi della luce) e un pilastro nello spartitraffico
            foreach (var (i, verso) in new[] { (luce0, 1f), (luce1, -1f) })
            {
                var z = sez[i]; float l = hw + 0.3f, y = Quota(i) - Soletta;
                Faccia(cemento, z.c - z.r * l + Vector3.up * -0.3f, z.c - z.r * l + Vector3.up * y, z.c + z.r * l + Vector3.up * y, z.c + z.r * l + Vector3.up * -0.3f, z.avanti * verso);
            }
            if (pilastro) cemento.AddCylinder(Punto(line, s).c, 0.45f, Altezza - Soletta + 0.1f, 8, -1f, false);
        }

        [System.Serializable] class Cartello { public string img; public float x, z, dx, dz, w, h, basso; }
        [System.Serializable] class Elenco { public List<Cartello> cartelli = new List<Cartello>(); }

        /// <summary>I cartelli di cartelli.json (Tools/genera_cartelli.py): lastra su due pali, l'immagine verso chi arriva.</summary>
        public static void Cartelli(SalentoWorld world, MeshBatcher solido, SalentoMaterials m)
        {
            var ta = Resources.Load<TextAsset>("Salento/cartelli");
            if (ta == null) return;
            var materiali = new Dictionary<Texture2D, Material>();
            foreach (var c in JsonUtility.FromJson<Elenco>(ta.text).cartelli)
            {
                var img = Resources.Load<Texture2D>("Salento/Cartelli/" + c.img);
                if (img == null) { Debug.LogWarning("[Salento] Manca l'immagine del cartello " + c.img); continue; }
                var p = new Vector3(c.x, 0f, c.z);
                var rot = Quaternion.LookRotation(new Vector3(c.dx, 0f, c.dz));
                for (int l = -1; l <= 1; l += 2)
                    solido.Get(m.Ferro).AddCylinder(p + rot * new Vector3(c.w * 0.3f * l, 0f, 0.1f), 0.06f, c.basso + c.h - 0.3f, 6);
                // fronte e retro rigidi: nel batch la lastra si piegherebbe con la pendenza del terreno
                var centro = p + rot * new Vector3(0f, c.basso + c.h * 0.5f, 0f);
                BillboardGenerator.Quad(world.BuildParent, BillboardGenerator.Mat(materiali, img), centro, rot, c.w, c.h);
                BillboardGenerator.Quad(world.BuildParent, m.Ferro, centro, rot * Quaternion.Euler(0f, 180f, 0f), c.w, c.h);
            }
        }
    }
}
