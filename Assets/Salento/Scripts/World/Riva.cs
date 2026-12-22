using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La riva: il fianco della terra verso il mare, lungo la linea di costa. Quattro tipi (li decide Tools/porti.py nei
    /// paesi, la mappa dei suoli fuori): banchina = muro di pietra col cordolo, scoglio = roccia vera (<see cref="Scogliera"/>):
    /// bassa e frastagliata, o a picco dove il rilievo dice che la costa è alta,
    /// massi = come lo scoglio ma sotto una scogliera di blocchi (i blocchi li mette Porti), spiaggia = la sabbia, che
    /// stende <see cref="Spiagge"/>. Davanti a tutte, una striscia di schiuma a pelo d'acqua.
    /// La linea va percorsa con la terra a sinistra, come la costa di OpenStreetMap.
    /// </summary>
    public static class Riva
    {
        public const string Scoglio = "scoglio", Spiaggia = "spiaggia", Banchina = "banchina", Massi = "massi";
        /// <summary>Qui la terra finisce sul fianco di un ponte, che costruisce <see cref="Mura"/>: niente riva.</summary>
        public const string Ponte = "ponte";
        const float Acqua = -0.6f;

        /// <summary>Un tratto di costa dello stesso tipo (x, z della mappa).</summary>
        public class Tratto { public string tipo; public List<Vector2> punti = new List<Vector2>(); }

        /// <summary>Dove finisce la terra dietro la linea di costa: il resto lo copre la striscia della riva.</summary>
        public static float Rientro(string tipo) => tipo == Banchina ? 1f : tipo == Spiaggia ? 2.5f : 1.6f;

        // Sezione dei massi, da terra verso il mare: metri dalla linea (positivo = in mare), quota, quanto segue il terreno,
        // quanto è irregolare, coordinata della texture.
        static readonly float[][] s_massi =
        {
            new[] { -3.0f, 0.012f, 1f, 0f, 0f }, new[] { -1.6f, 0.02f, 1f, 0.05f, 0.14f }, new[] { 0f, -0.05f, 1f, 0.12f, 0.30f },
            new[] { 1.8f, -0.62f, 0.4f, 0.18f, 0.52f }, new[] { 4.4f, -1.70f, 0f, 0.25f, 0.75f }, new[] { 6.8f, -3.20f, 0f, 0f, 1f },
        };

        /// <summary>capo = metri dal punto più vicino in cui la roccia finisce e comincia altro (spiaggia, banchina).</summary>
        internal struct Stazione { public Vector2 p, n; public float s, capo; }

        /// <summary>Metà della banchina davanti a un porto fuori dai paesi (m).</summary>
        const float MezzoApprodo = 12f;

        /// <summary>
        /// La costa in scala divisa per tipo, senza i pezzi che cadono dentro un paese di mare: lì c'è la costa vera. Davanti ai porti
        /// fuori dai paesi una piccola banchina, se no la barca sarebbe fra gli scogli.
        /// </summary>
        /// <param name="giro">la linea di costa, con la terra a sinistra e chiusa (l'ultimo punto è il primo)</param>
        /// <param name="fuori">metri dal bordo del paese di mare più vicino, negativi dentro</param>
        /// <param name="tipo">tipo di riva in un punto</param>
        /// <param name="approdi">punti della riva dove stanno i porti fuori dai paesi</param>
        public static List<Tratto> InScala(List<Vector2> giro, System.Func<Vector2, float> fuori, System.Func<Vector2, string> tipo, List<Vector2> approdi)
        {
            var tratti = new List<Tratto>();
            Tratto ora = null;
            for (int i = 0; i + 1 < giro.Count; i++)
                // vicino a un paese di mare o a un porto si va a passi corti, così la riva cambia proprio sul bordo
                foreach (var (da, a) in Dividi(giro[i], giro[i + 1], fuori, approdi))
                {
                    Vector2 mezzo = (da + a) * 0.5f;
                    if (fuori(mezzo) < 0f) { ora = null; continue; }
                    string t = Approdo(mezzo, approdi) < 0f ? Banchina : tipo(mezzo);
                    if (ora == null || ora.tipo != t)
                    {
                        ora = new Tratto { tipo = t };
                        ora.punti.Add(da);
                        tratti.Add(ora);
                    }
                    ora.punti.Add(a);
                }
            return tratti;
        }

        static float Approdo(Vector2 p, List<Vector2> approdi)
        {
            float d = float.MaxValue;
            foreach (var a in approdi) d = Mathf.Min(d, (a - p).magnitude - MezzoApprodo);
            return d;
        }

        /// <summary>Divide un lato a metà finché ogni pezzo sta tutto da una parte dei bordi, o è corto 3 metri.</summary>
        static IEnumerable<(Vector2 da, Vector2 a)> Dividi(Vector2 da, Vector2 a, System.Func<Vector2, float> fuori, List<Vector2> approdi)
        {
            Vector2 m = (da + a) * 0.5f;
            float mezzo = (a - da).magnitude * 0.5f;
            if (mezzo <= 1.5f || Mathf.Min(Mathf.Abs(fuori(m)), Mathf.Abs(Approdo(m, approdi))) > mezzo + 1f) { yield return (da, a); yield break; }
            foreach (var x in Dividi(da, m, fuori, approdi)) yield return x;
            foreach (var x in Dividi(m, a, fuori, approdi)) yield return x;
        }

        /// <summary>Un raccordo sul bordo del paese che parte da una spiaggia, o ci arriva: è spiaggia anche lui, non uno scoglio.</summary>
        public static bool VicinoASpiaggia(Tratto raccordo, List<Tratto> costa)
        {
            foreach (var t in costa)
            {
                if (t.tipo != Spiaggia) continue;
                foreach (var p in t.punti)
                    if ((p - raccordo.punti[0]).sqrMagnitude < 400f || (p - raccordo.punti[raccordo.punti.Count - 1]).sqrMagnitude < 400f) return true;
            }
            return false;
        }

        /// <summary>Costruisce la riva di una catena di tratti (ognuno comincia dove finisce il precedente).</summary>
        /// <param name="terra">dove mettere un tipo di riva (materiale e zona)</param>
        /// <param name="schiuma">null = niente schiuma (acque chiuse)</param>
        /// <param name="passo">1 nei paesi; fuori la costa è in scala e bastano punti più radi</param>
        /// <param name="dietro">metri in più coperti verso terra (il bordo frastagliato della terra in scala)</param>
        /// <param name="ferma">c'è terra in quel punto? Così nelle insenature strette le pareti di fronte non si toccano</param>
        /// <param name="lastroni">larghezza del piano di pietra dietro il bordo delle banchine (nei moletti: metà molo)</param>
        public static void Costruisci(List<Tratto> tratti, System.Func<string, Vector2, MeshBuilder> terra,
            System.Func<Vector2, MeshBuilder> schiuma, float passo = 1f, float dietro = 0f, float lastroni = 2.6f, System.Func<Vector2, bool> ferma = null)
        {
            // catene: i tratti attaccati si percorrono insieme, così le strisce non si aprono dove il tipo cambia
            int da = 0;
            while (da < tratti.Count)
            {
                int a = da + 1;
                while (a < tratti.Count && (tratti[a].punti[0] - tratti[a - 1].punti[tratti[a - 1].punti.Count - 1]).sqrMagnitude < 0.01f) a++;
                Catena(tratti.GetRange(da, a - da), terra, schiuma, passo, dietro, lastroni, ferma);
                da = a;
            }
        }

        static void Catena(List<Tratto> tratti, System.Func<string, Vector2, MeshBuilder> terra, System.Func<Vector2, MeshBuilder> schiuma, float passo, float dietro, float lastroni, System.Func<Vector2, bool> ferma)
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
                if (k == Spiaggia || k == Ponte) { i = j + 1; continue; }
                // da i a j lo stesso tipo: le stazioni, coi vertici veri della linea sempre dentro
                var st = new List<Stazione>();
                float lato = k == Scoglio ? (passo > 1f ? PassoScala : PassoPaese) : (k == Banchina ? 7f : 2.4f) * passo;
                for (int q = i; q <= j; q++)
                {
                    float fitto = lato;
                    if (k == Scoglio && passo > 1f)   // dove la costa è bassa bastano punti più radi
                    {
                        Vector2 m = (p[q] + p[q + 1]) * 0.5f;
                        if (Mathf.Max(Rilievo.QuotaBassa(m.x, m.y), Mathf.Max(Rilievo.QuotaBassa(p[q].x, p[q].y), Rilievo.QuotaBassa(p[q + 1].x, p[q + 1].y))) < 1.5f) fitto = 9f;
                        if (lung[q + 1] - lung[q] > 1500f) fitto = 50f;     // il bordo della mappa: dritto per chilometri
                    }
                    int n = Mathf.Max(1, Mathf.CeilToInt((lung[q + 1] - lung[q]) / fitto));
                    for (int e = 0; e < n || (q == j && e == n); e++) st.Add(new Stazione { s = Mathf.Lerp(lung[q], lung[q + 1], (float)e / n) });
                }
                float finestra = 3f * passo;
                bool gira = chiusa && i == 0 && j == p.Count - 2;     // un giro tutto uguale: non ha capi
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
                    x.capo = gira ? 1e3f : Mathf.Min(x.s - lung[i], lung[j + 1] - x.s);
                    st[e] = x;
                }
                // a pezzi di una cinquantina di metri: ognuno finisce nella sua zona della mappa
                int per = Mathf.Max(4, Mathf.RoundToInt(48f * (k == Scoglio ? 1f : passo) / lato));
                for (int e = 0; e + 1 < st.Count; e += per)
                {
                    int f = Mathf.Min(st.Count - 1, e + per);
                    var pezzo = st.GetRange(e, f - e + 1);
                    Vector2 qui = pezzo[pezzo.Count / 2].p;
                    if (k == Banchina) Muro(pezzo, terra(k, qui), lastroni);
                    else if (k == Scoglio) Scogliera(pezzo, terra(k, qui), passo > 1f, dietro, oltre, ferma, e == 0 && !gira, f == st.Count - 1 && !gira);
                    else Pendio(pezzo, terra(k, qui), dietro, oltre, e == 0, f == st.Count - 1);
                    if (schiuma != null && k != Scoglio) Schiuma(pezzo, k, schiuma(qui));
                    if (schiuma != null && k == Scoglio) Risacca(pezzo, passo > 1f, dietro, oltre, ferma, schiuma(qui));
                }
                i = j + 1;
            }
        }

        static Vector3 In3(Vector2 p, float y) => new Vector3(p.x, y, p.y);

        /// <summary>Il fondo sotto i massi: una superficie sola, con le normali morbide.</summary>
        static void Pendio(List<Stazione> st, MeshBuilder mb, float dietro, float oltre, bool tappoDa, bool tappoA)
        {
            var sez = s_massi;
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
                    mb.uvs.Add(new Vector2(Mathf.Min(1f, k * 0.6f), 0f));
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

        // ------------------------------------------------------------------ scogliera
        // Nella uv.x dei vertici c'è quanto è scoglio (0 = ancora terreno, 1 = roccia): lo shader ci sfrangia l'orlo. Nella uv.y il
        // buio delle grotte.

        /// <summary>Metri fra una sezione e l'altra: fuori dai paesi (costa in scala) e dentro.</summary>
        const float PassoScala = 4.6f, PassoPaese = 3f;
        /// <summary>Righe della sezione di uno scoglio, da terra al fondale.</summary>
        const int Righe = 13;
        // La parete a picco, a gradoni come il calcare vero: quanta parte della sporgenza e quanta della discesa si è fatta a ogni riga
        // (fianco ripido, cengia, fianco ripido, cengia, fianco ripido, piede).
        static readonly float[] s_fuori = { 0.09f, 0.30f, 0.37f, 0.60f, 0.67f, 0.82f }, s_giu = { 0.31f, 0.35f, 0.61f, 0.66f, 0.90f, 1f };
        /// <summary>Buio dentro le grotte, riga per riga.</summary>
        static readonly float[] s_buio = { 0f, 0f, 0f, 0f, 0f, 0f, 0f, 0.35f, 0.75f, 1f, 0.85f, 0.15f, 0f };

        /// <summary>
        /// La sezione della scogliera in un punto della costa. Dove il terreno arriva basso al mare: una piattaforma di roccia larga
        /// qui un metro e là sei, bucata di pozze. Dove arriva alto (rilievo.bytes, Tools/genera_rilievo.py): parete a gradoni con
        /// contrafforti e rientri, un piede a pelo d'acqua dove ci si tira su nuotando e, ogni tanto, una frana di detriti che scende
        /// fino al mare: da lì si risale a piedi. Al piede delle pareti alte si apre qualche grotta, col fondo che si tocca a nuoto.
        /// </summary>
        /// <returns>quanto sporge il piede dalla linea di costa (m)</returns>
        internal static float Profilo(Stazione x, bool inScala, float dietro, float oltre, System.Func<Vector2, bool> ferma, Vector3[] r, int i, out float alto, out float frana, out float grotta)
        {
            Vector2 p = x.p, n = x.n;
            alto = Rilievo.QuotaBassa(p.x - n.x, p.y - n.y);
            float ripa = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(1.2f, 4.5f, alto));
            float largo = Rumore(p * 0.045f + new Vector2(31f, 7f)), medio = Rumore(p * 0.14f + new Vector2(5f, 61f)), fine = Rumore(p * 0.47f + new Vector2(17f, 3f));
            // una frana ogni duecento metri circa, a caso dentro il suo pezzo: chi cade in mare trova sempre da dove risalire
            int pezzo = Mathf.FloorToInt(x.s / 210f);
            float centro = (pezzo + 0.15f + 0.7f * Nodo(pezzo * 71 + 3, 19)) * 210f, mezza = 6f + 7f * Nodo(pezzo * 37 + 5, 83);
            frana = ripa * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(mezza + 7f, mezza, Mathf.Abs(x.s - centro) + 3f * (fine - 0.5f)));
            float capo = Mathf.Clamp01(x.capo / 9f);
            // contrafforti e canaloni (ogni 15-20 m), l'orlo che avanza e si ritira, cenge che ora ci sono e ora no
            float contra = 1f - Mathf.Abs(2f * Rumore(p * 0.062f + new Vector2(12f, 33f)) - 1f);
            float orlo = Mathf.Min(1f, alto * 0.09f) * (7f * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.25f, 0.8f, Rumore(p * 0.036f + new Vector2(63f, 2f)))) + 2.2f * medio);
            float cengia = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.36f, 0.6f, Rumore(p * 0.027f + new Vector2(8f, 71f))));
            float corsa = alto * Mathf.Lerp(0.07f + 0.36f * contra * contra + 0.10f * fine, 1.3f, frana);
            float piatta = Mathf.Lerp(0.4f, Mathf.Lerp(0.8f, inScala ? 7f : 4f, largo * largo * 1.4f), capo);
            float piede = 0.5f + 3.4f * capo * Rumore(p * 0.09f + new Vector2(44f, 9f));
            // davanti c'è altra terra (insenatura): ognuna delle due rive si ferma prima di metà
            if (ferma != null)
                for (float d = 4f; d < (orlo + corsa + piede) * 2.2f + 6f; d += 4f)
                    if (ferma(p + n * d))
                    {
                        float k = Mathf.Min(1f, d * 0.43f / Mathf.Max(orlo + corsa + piede + 3.8f, 0.1f));
                        orlo *= k; corsa *= k; piede *= k; piatta = Mathf.Min(piatta, d * 0.3f);
                        break;
                    }

            // dietro l'orlo: il terreno, con la roccia che affiora
            for (int k = 0; k < 3; k++)
            {
                float o = k == 0 ? -5f - dietro : k == 1 ? -2.4f - 1.4f * fine : -0.7f;
                Vector2 q = p + n * (o + oltre);
                float su = k == 0 ? 0f : k == 1 ? 0.7f * Mathf.Max(0f, medio - 0.45f) : 1.1f * Mathf.Max(0f, fine - 0.35f);
                r[i + k] = In3(q, Rilievo.QuotaBassa(q.x, q.y) + 0.015f + su);
            }
            float base_ = 0.15f + 0.75f * medio;
            grotta = (1f - frana) * Mathf.InverseLerp(5f, 8f, alto) * Mathf.InverseLerp(9f, 20f, x.capo) * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.73f, 0.8f, Rumore(p * 0.021f + new Vector2(140f, 27f))));
            float volta = Mathf.Min(alto * 0.42f, 3.2f + 2.2f * largo);
            for (int k = 3; k < Righe; k++)
            {
                // piattaforma bassa
                float t = (k - 3) / 7f, ob, yb;
                if (k <= 10)
                {
                    ob = 0.7f + piatta * t + (Rumore(p * 0.33f + new Vector2(k * 7.3f, k * 3.1f)) - 0.5f) * 0.12f * piatta;
                    Vector2 q = p + n * ob;
                    float scabro = Rumore(q * 0.27f + new Vector2(3f, 90f)) * 0.55f + Rumore(q * 0.83f) * 0.45f;
                    float pozza = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.62f, 0.74f, Rumore(q * 0.19f + new Vector2(70f, 20f)))) * Mathf.Clamp01(piatta - 1.5f);
                    yb = -0.75f + 1.9f * scabro - pozza * 0.95f - 0.45f * t * t;
                    if (k == 3) yb = Mathf.Max(yb, 0.05f);
                }
                else { ob = 0.7f + piatta + (k - 10) * 1.4f; yb = k == 11 ? -1.1f : -3.2f; }
                ob += Mathf.Max(0f, alto) * 0.2f;

                // parete
                float oa, ya;
                if (k == 3) { oa = 0.3f + orlo; ya = alto - 0.05f - Mathf.Min(1.4f, alto * 0.08f) * fine; }
                else if (k <= 9)
                {
                    int g = k - 4;
                    float onda = Rumore(p * 0.2f + new Vector2(g * 13.7f, g * 5.1f)) - 0.5f, strato = Rumore(p * 0.05f + new Vector2(g / 2 * 9.1f, 50f)) - 0.5f;
                    float giu = Mathf.Lerp(s_giu[g] + (g < 5 ? strato * 0.26f + onda * 0.05f : 0f), (g + 1) / 6f, frana);
                    float gradino = g == 1 || g == 3 ? Mathf.Lerp(s_fuori[g - 1] + 0.03f, s_fuori[g], cengia) : s_fuori[g];
                    float fuori = Mathf.Lerp(gradino + onda * 0.30f, (g + 1) / 6f + onda * 0.04f, frana);
                    // la battigia scava la roccia: qua e là il piede rientra sotto lo sbalzo
                    if (g == 5) fuori -= (1f - frana) * 0.2f * Mathf.InverseLerp(0.45f, 0.7f, largo);
                    oa = 0.6f + orlo + corsa * fuori + onda * (1f - frana) * Mathf.Min(2.4f, alto * 0.13f);
                    ya = Mathf.Lerp(alto, base_, giu) + frana * (onda + fine - 0.5f) * Mathf.Min(0.7f, alto * 0.06f) * (g < 5 ? 1f : 0.3f);
                }
                else if (k == 10) { oa = 0.6f + orlo + corsa + piede; ya = -0.25f + 0.6f * fine; }
                else { oa = 0.6f + orlo + corsa + piede + (k - 10) * 1.6f; ya = k == 11 ? -1.05f : -3.2f; }
                if (grotta > 0f && k >= 6 && k <= 11)
                {
                    // labbro della volta, volta, fondo, spiaggetta, e il pavimento che scende sott'acqua fino all'imbocco
                    float fondo = 0.6f + orlo + corsa * 0.8f - 5f - 7f * largo;
                    float og = k == 6 ? oa : k == 7 ? oa - 1.2f : k == 8 ? Mathf.Lerp(oa, fondo, 0.55f) : k == 9 ? fondo : k == 10 ? fondo + 2.5f : oa;
                    float yg = k == 6 ? volta + 0.9f : k == 7 ? volta : k == 8 ? volta * (0.75f + 0.3f * fine) : k == 9 ? 0.5f + 0.4f * fine : k == 10 ? -0.75f : -1.5f;
                    oa = Mathf.Lerp(oa, og, grotta); ya = Mathf.Lerp(ya, yg, grotta);
                }

                r[i + k] = In3(p + n * (oltre + Mathf.Lerp(ob, oa, ripa)), Mathf.Lerp(yb, ya, ripa));
            }
            return Mathf.Lerp(piatta + 0.7f, orlo + corsa + piede + 0.6f, ripa);
        }

        /// <summary>Scogliera: la sezione di <see cref="Profilo"/> tirata lungo la costa, a facce sfaccettate, più scogli e massi sparsi.</summary>
        static void Scogliera(List<Stazione> st, MeshBuilder mb, bool inScala, float dietro, float oltre, System.Func<Vector2, bool> ferma, bool tappoDa, bool tappoA)
        {
            int w = Righe, n = st.Count;
            var g = new Vector3[n * w];
            var liscia = new Vector3[n * w];
            var grotte = new float[n];
            for (int s = 0; s < n; s++)
            {
                float sporge = Profilo(st[s], inScala, dietro, oltre, ferma, g, s * w, out float alto, out float frana, out grotte[s]);
                if (s + 1 < n && grotte[s] < 0.05f) Sparsi(st[s], mb, g, s * w, sporge + oltre, alto, frana, inScala, ferma);
            }
            for (int s = 0; s + 1 < n; s++)
                for (int k = 0; k + 1 < w; k++)
                {
                    int a = s * w + k, b = a + w;
                    Vector3 f = Vector3.Cross(g[b + 1] - g[a], g[a + 1] - g[b]);      // le due diagonali: la faccia media
                    liscia[a] += f; liscia[b] += f; liscia[a + 1] += f; liscia[b + 1] += f;
                }
            for (int i = 0; i < liscia.Length; i++) liscia[i] = liscia[i].sqrMagnitude > 1e-8f ? liscia[i].normalized : Vector3.up;
            for (int s = 0; s + 1 < n; s++)
                for (int k = 0; k + 1 < w; k++)
                {
                    int a = s * w + k, b = a + w, o = mb.vertices.Count;
                    Vector3 f = Vector3.Cross(g[b + 1] - g[a], g[a + 1] - g[b]).normalized;
                    float spigolo = k == 0 ? 0f : k > 9 ? 0.2f : 0.62f;               // dietro l'orlo si fonde col terreno, sotto è roccia viva
                    for (int q = 0; q < 4; q++)
                    {
                        int v = q == 0 ? a : q == 1 ? b : q == 2 ? b + 1 : a + 1;
                        mb.vertices.Add(g[v]);
                        mb.normals.Add(Vector3.Lerp(k == 0 && (v % w) == 0 ? Vector3.up : liscia[v], f, spigolo).normalized);
                        mb.uvs.Add(new Vector2(Mathf.Min(1f, (v % w) * 0.5f), grotte[v / w] * s_buio[v % w]));
                    }
                    // la diagonale cambia verso a caso: niente righe tutte uguali
                    bool dritta = Nodo(Mathf.RoundToInt(g[a].x * 3f), Mathf.RoundToInt(g[a].z * 3f)) < 0.5f;
                    int d = dritta ? 0 : 1;
                    mb.triangles.Add(o + d); mb.triangles.Add(o + 1 + d); mb.triangles.Add(o + 2 + d);
                    mb.triangles.Add(o + d); mb.triangles.Add(o + 2 + d); mb.triangles.Add(o + (3 + d) % 4);
                }
            if (tappoDa) Chiudi(mb, g, 0, false);
            if (tappoA) Chiudi(mb, g, (n - 1) * w, true);
        }

        /// <summary>Dove la scogliera finisce si vede di lato: la sezione si chiude.</summary>
        static void Chiudi(MeshBuilder mb, Vector3[] g, int da, bool fine)
        {
            Vector3 a = g[da], z = g[da + Righe - 1];
            Vector3 n = Vector3.Cross(Vector3.up, z - a).normalized * (fine ? -1f : 1f);
            int o = mb.vertices.Count;
            mb.vertices.Add(new Vector3(a.x, -3.2f, a.z)); mb.normals.Add(n); mb.uvs.Add(Vector2.right);
            for (int k = 0; k < Righe; k++) { mb.vertices.Add(g[da + k]); mb.normals.Add(n); mb.uvs.Add(Vector2.right); }
            for (int k = 1; k < Righe; k++)
            {
                mb.triangles.Add(o); mb.triangles.Add(o + (fine ? k + 1 : k)); mb.triangles.Add(o + (fine ? k : k + 1));
            }
        }

        /// <summary>Massi caduti sulle frane e al piede delle pareti; fuori dai paesi anche scogli che affiorano e, davanti alle pareti
        /// alte, qualche faraglione.</summary>
        static void Sparsi(Stazione x, MeshBuilder mb, Vector3[] g, int i, float sporge, float alto, float frana, bool inScala, System.Func<Vector2, bool> ferma)
        {
            int sx = Mathf.RoundToInt(x.p.x * 2f), sy = Mathf.RoundToInt(x.p.y * 2f);
            float C(int k) => Nodo(sx + k * 101, sy - k * 57);
            float passo = inScala ? PassoScala : PassoPaese;
            // sulla frana, a una riga a caso fra l'orlo e l'acqua
            if (frana > 0.4f && C(1) < passo * 0.2f)
            {
                int k = 5 + (int)(C(2) * 5.99f);
                Masso(mb, Vector3.Lerp(g[i + k - 1], g[i + k], C(3)), 0.5f + 1.3f * C(4) * C(4), 0.8f, C(5));
            }
            // al piede della parete
            else if (alto > 4f && C(1) < passo * 0.05f) Masso(mb, g[i + 9 + (int)(C(2) * 1.99f)], 0.6f + 1.4f * C(4), 0.85f, C(5));
            if (!inScala || x.capo < 14f) return;
            bool alta = alto > 7f;
            float raro = C(6);
            if (raro > (alta ? 0.075f : 0.11f)) return;
            bool faraglione = alta && raro < 0.012f;
            float raggio = faraglione ? 2.6f + 2.4f * C(8) : 0.7f + 2f * C(8) * C(8);
            Vector2 q = x.p + x.n * (sporge + raggio + (faraglione ? 5f : 1.5f) + 9f * C(7));
            for (int k = 0; ferma != null && k < 4; k++)      // non in bocca a un'insenatura
                if (ferma(q + new Vector2(k == 0 ? 1f : k == 1 ? -1f : 0f, k == 2 ? 1f : k == 3 ? -1f : 0f) * (raggio + 7f))) return;
            Masso(mb, In3(q, faraglione ? -0.4f : -0.75f + raggio * 0.12f), raggio, faraglione ? 1.4f + 0.9f * C(9) : 0.55f + 0.3f * C(9), C(5));
        }

        // icosaedro: 12 punti, 20 facce
        static readonly Vector3[] s_ico =
        {
            new Vector3(-0.526f, 0.851f, 0f), new Vector3(0.526f, 0.851f, 0f), new Vector3(-0.526f, -0.851f, 0f), new Vector3(0.526f, -0.851f, 0f),
            new Vector3(0f, -0.526f, 0.851f), new Vector3(0f, 0.526f, 0.851f), new Vector3(0f, -0.526f, -0.851f), new Vector3(0f, 0.526f, -0.851f),
            new Vector3(0.851f, 0f, -0.526f), new Vector3(0.851f, 0f, 0.526f), new Vector3(-0.851f, 0f, -0.526f), new Vector3(-0.851f, 0f, 0.526f),
        };
        static readonly int[] s_facce =
        {
            0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8,
            3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1,
        };

        /// <summary>Un masso a facce vive, girato e ammaccato a caso; alto = altezza rispetto alla larghezza.</summary>
        static void Masso(MeshBuilder mb, Vector3 c, float raggio, float alto, float caso)
        {
            var q = Quaternion.Euler(caso * 60f - 30f, caso * 3600f, (caso * 7f % 1f) * 50f - 25f);
            int s = Mathf.RoundToInt(caso * 60000f);
            var v = new Vector3[12];
            for (int k = 0; k < 12; k++)
            {
                Vector3 d = q * (s_ico[k] * (raggio * (0.72f + 0.56f * Nodo(s + k * 31, k * 7 + 5))));
                v[k] = c + new Vector3(d.x, d.y * alto, d.z);
            }
            for (int t = 0; t < 60; t += 3)
            {
                Vector3 a = v[s_facce[t]], b = v[s_facce[t + 1]], e = v[s_facce[t + 2]];
                Vector3 n = Vector3.Cross(b - a, e - a).normalized;
                int o = mb.vertices.Count;
                foreach (var p in new[] { a, b, e }) { mb.vertices.Add(p); mb.normals.Add(n); mb.uvs.Add(Vector2.right); }
                mb.triangles.Add(o); mb.triangles.Add(o + 1); mb.triangles.Add(o + 2);
            }
        }

        /// <summary>La schiuma attorno allo scoglio: segue il piede della roccia, che sporge ora poco ora tanto.</summary>
        static void Risacca(List<Stazione> st, bool inScala, float dietro, float oltre, System.Func<Vector2, bool> ferma, MeshBuilder mb)
        {
            var g = new Vector3[Righe];
            int off = mb.vertices.Count;
            foreach (var x in st)
            {
                float o = Profilo(x, inScala, dietro, oltre, ferma, g, 0, out _, out _, out _) + oltre;
                for (int k = 0; k < 2; k++)
                {
                    mb.vertices.Add(In3(x.p + x.n * (k == 0 ? o - 0.2f : o + 4.2f), Acqua + 0.02f));
                    mb.normals.Add(Vector3.up);
                    mb.uvs.Add(new Vector2(x.s, k));
                }
            }
            for (int s = 0; s + 1 < st.Count; s++)
            {
                int q = off + s * 2;
                mb.triangles.Add(q); mb.triangles.Add(q + 2); mb.triangles.Add(q + 3);
                mb.triangles.Add(q); mb.triangles.Add(q + 3); mb.triangles.Add(q + 1);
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
            float da = tipo == Banchina ? 0f : 0.6f, a = tipo == Banchina ? 1.3f : tipo == Massi ? 5.8f : 5f;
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
        internal static float Rumore(Vector2 p)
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
