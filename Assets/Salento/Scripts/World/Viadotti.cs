using System.Collections.Generic;
using UnityEngine;
using Sezione = Salento.World.Superstrada.Sezione;

namespace Salento.World
{
    /// <summary>
    /// Ponti di strade e ferrovia. Si sale su un terrapieno con le scarpate d'erba; dove la terra non ci sta (contro la strada
    /// di sotto, nei paesi) spunta il muro. Dove stanno i ponti lo dice strade.json ("ponti" e "rialzi"); quelli della ferrovia
    /// li monta Ferrovia.cs con i pezzi di qui. Si lavora in piano: la quota la mette il rilievo.
    /// Disegni: Tools/modelli/ponti.py.
    /// </summary>
    public static class Viadotti
    {
        /// <summary>Altezza della strada sul ponte, e quanto è spessa la soletta sopra le travi.</summary>
        const float Altezza = 6f, Soletta = 0.35f, Trave = 0.75f;
        /// <summary>Metri di scarpata per ogni metro di altezza.</summary>
        public const float Pendenza = 1.5f;
        /// <summary>Quanto possono allargarsi le scarpate oltre l'asfalto: qui niente alberi, muretti e cartelloni.</summary>
        public const float Ingombro = 11f;

        /// <summary>Metri di muro per ogni ripetizione del disegno: per il lungo, dall'alto in basso.</summary>
        static readonly Vector2 GranaCemento = new Vector2(4f, 6.4f);
        public static readonly Vector2 GranaTufo = new Vector2(4f, 2f);

        // ---- pezzi comuni ----

        /// <summary>Quad con le coordinate della texture vertice per vertice, rivolto dalla parte di 'fuori'.</summary>
        internal static void Faccia(MeshBuilder b, Vector3 p, Vector3 q, Vector3 r, Vector3 s, Vector2 tp, Vector2 tq, Vector2 tr, Vector2 ts, Vector3 fuori)
        {
            bool gira = Vector3.Dot(Vector3.Cross(q - p, s - p) + Vector3.Cross(s - r, q - r), fuori) < 0f;
            if (gira) b.AddQuad(s, r, q, p); else b.AddQuad(p, q, r, s);
            int n = b.uvs.Count - 4;
            b.uvs[n] = gira ? ts : tp;
            b.uvs[n + 1] = gira ? tr : tq;
            b.uvs[n + 2] = gira ? tq : tr;
            b.uvs[n + 3] = gira ? tp : ts;
        }

        /// <summary>Faccia di muro da a (metri s0) a b (metri s1): 'giu' e 'su' sono le altezze ai due capi, il disegno parte dall'alto.</summary>
        internal static void Muro(MeshBuilder m, Vector3 a, Vector3 b, Vector2 giu, Vector2 su, float s0, float s1, Vector2 grana, Vector3 fuori)
        {
            Vector2 T(float s, float y, float cima) => new Vector2(s / grana.x, 1f + (y - cima) / grana.y);
            float v = Mathf.Floor(s0 / grana.x) * grana.x;
            s0 -= v; s1 -= v;
            Faccia(m, a + Vector3.up * giu.x, a + Vector3.up * su.x, b + Vector3.up * su.y, b + Vector3.up * giu.y,
                T(s0, giu.x, su.x), T(s0, su.x, su.x), T(s1, su.y, su.y), T(s1, giu.y, su.y), fuori);
        }

        /// <summary>Faccia stretta e lunga (cordoli, travi) da p-q (metri s0) a s-r (metri s1): prende la parte bassa del disegno, senza colature.</summary>
        static void Fascia(MeshBuilder m, Vector3 p, Vector3 q, Vector3 r, Vector3 s, float s0, float s1, Vector3 fuori)
        {
            float v = Mathf.Floor(s0 / 4f), u0 = s0 / 4f - v, u1 = s1 / 4f - v, h = 0.02f + Vector3.Distance(p, q) / 4f;
            Faccia(m, p, q, r, s, new Vector2(u0, 0.02f), new Vector2(u0, h), new Vector2(u1, h), new Vector2(u1, 0.02f), fuori);
        }

        /// <summary>Striscia piana fra due sezioni, da l0 a l1 metri di lato, con la texture che segue il mondo (come AddRibbon).</summary>
        static void Piano(MeshBuilder m, Sezione a, Sezione b, float l0, float l1, float ya0, float ya1, float yb0, float yb1, float grana)
        {
            Vector3 p = a.c + a.r * l0 + Vector3.up * ya0, q = b.c + b.r * l0 + Vector3.up * yb0, r = b.c + b.r * l1 + Vector3.up * yb1, s = a.c + a.r * l1 + Vector3.up * ya1;
            Vector2 T(Vector3 v) => new Vector2(v.x, v.z) * grana;
            Faccia(m, p, q, r, s, T(p), T(q), T(r), T(s), Vector3.up);
        }

        /// <summary>Asta sottile a sezione quadrata fra due punti (corrimano, paletti, montanti).</summary>
        internal static void Asta(MeshBuilder m, Vector3 p, Vector3 q, float lato)
        {
            Vector3 d = (q - p).normalized, x = Vector3.Cross(Mathf.Abs(d.y) > 0.9f ? Vector3.forward : Vector3.up, d).normalized * (lato * 0.5f), y = Vector3.Cross(d, x);
            Superstrada.Faccia(m, p + x - y, p + x + y, q + x + y, q + x - y, x);
            Superstrada.Faccia(m, p - x - y, p - x + y, q - x + y, q - x - y, -x);
            Superstrada.Faccia(m, p + y - x, p + y + x, q + y + x, q + y - x, y);
            Superstrada.Faccia(m, p - y - x, p - y + x, q - y + x, q - y - x, -y);
        }

        /// <summary>Un fianco del rilevato: la scarpata d'erba e, dove non ci sta tutta, il muro che spunta sopra la terra.</summary>
        /// <param name="alto">altezza del ciglio sul terreno, sezione per sezione</param>
        /// <param name="ciglio">metri dall'asse al ciglio, positivi a destra</param>
        /// <param name="posto">quanti metri liberi ci sono attorno a un punto (0 o meno: niente scarpata)</param>
        /// <param name="spallaA">il ponte comincia subito prima della prima sezione: lì la terra scende a zero</param>
        /// <param name="spallaB">lo stesso, dopo l'ultima</param>
        /// <returns>altezza della terra contro il ciglio: dove è più bassa di 'alto' c'è il muro</returns>
        internal static float[] Fianco(MeshBuilder terra, MeshBuilder muro, Vector2 grana, List<Sezione> sez, float[] alto, float ciglio,
            System.Func<Vector3, float> posto, bool spallaA, bool spallaB)
        {
            int n = sez.Count;
            float v = Mathf.Sign(ciglio);
            var largo = new float[n];
            for (int i = 0; i < n; i++)
            {
                if ((i == 0 && spallaA) || (i == n - 1 && spallaB)) continue;
                float serve = Mathf.Max(0f, alto[i]) * Pendenza, w = 0f;
                while (w < serve)
                {
                    float libero = posto(sez[i].c + sez[i].r * (ciglio + v * w));
                    if (libero < 0.1f) break;
                    w += Mathf.Min(libero, 1.5f);
                }
                largo[i] = Mathf.Min(w, serve);
            }
            // verso le spalle e gli ostacoli la terra scende con la stessa pendenza, non di colpo
            for (int i = 1; i < n; i++) largo[i] = Mathf.Min(largo[i], largo[i - 1] + sez[i].s - sez[i - 1].s);
            for (int i = n - 2; i >= 0; i--) largo[i] = Mathf.Min(largo[i], largo[i + 1] + sez[i + 1].s - sez[i].s);

            var cima = new float[n];
            for (int i = 0; i < n; i++) cima[i] = largo[i] / Pendenza;
            // profilo della scarpata: piena in alto, si allarga dolce al piede (x = quanto in fuori, y = quanto in alto)
            var profilo = new[] { new Vector2(0f, 1f), new Vector2(0.72f, 0.24f), new Vector2(1f, -0.02f) };
            for (int i = 0; i + 1 < n; i++)
            {
                Sezione a = sez[i], b = sez[i + 1];
                Vector3 fuori = a.r * v;
                if (alto[i] - cima[i] > 0.05f || alto[i + 1] - cima[i + 1] > 0.05f)
                    Muro(muro, a.c + a.r * ciglio, b.c + b.r * ciglio, new Vector2(Mathf.Min(cima[i], alto[i]) - 0.3f, Mathf.Min(cima[i + 1], alto[i + 1]) - 0.3f),
                        new Vector2(alto[i], alto[i + 1]), a.s, b.s, grana, fuori);
                if (largo[i] < 0.05f && largo[i + 1] < 0.05f) continue;
                Vector3 P(Sezione z, int k, Vector2 q) => z.c + z.r * (ciglio + v * largo[k] * q.x) + Vector3.up * (cima[k] * q.y - 0.02f);
                for (int k = 0; k + 1 < profilo.Length; k++)
                {
                    Vector2 q = profilo[k], r = profilo[k + 1];
                    // nella texture c'è l'altezza da terra: lo shader del terreno ci fa crescere l'erba (Terreno.shader, _Scarpata)
                    Faccia(terra, P(a, i, q), P(b, i + 1, q), P(b, i + 1, r), P(a, i, r),
                        new Vector2(cima[i] * q.y, 0f), new Vector2(cima[i + 1] * q.y, 0f), new Vector2(cima[i + 1] * r.y, 0f), new Vector2(cima[i] * r.y, 0f), fuori + Vector3.up);
                }
            }
            return cima;
        }

        /// <summary>Cordolo sopra un muro o sul bordo del ponte, da 'dentro' a 'fuori' metri dall'asse, che sporge di 8 cm.</summary>
        internal static void Cordolo(MeshBuilder m, Sezione a, Sezione b, float ya, float yb, float dentro, float fuori, float su, float giu, bool capoA, bool capoB)
        {
            float v = Mathf.Sign(fuori), e = fuori + 0.08f * v;
            Vector3 A(float l, float y) => a.c + a.r * l + Vector3.up * (ya + y);
            Vector3 B(float l, float y) => b.c + b.r * l + Vector3.up * (yb + y);
            Fascia(m, A(dentro, -0.05f), A(dentro, su), B(dentro, su), B(dentro, -0.05f), a.s, b.s, a.r * -v);
            Fascia(m, A(dentro, su), A(e, su), B(e, su), B(dentro, su), a.s, b.s, Vector3.up);
            Fascia(m, A(e, -giu), A(e, su), B(e, su), B(e, -giu), a.s, b.s, a.r * v);
            Superstrada.Faccia(m, A(fuori, -giu), A(e, -giu), B(e, -giu), B(fuori, -giu), Vector3.down);
            if (capoA) Superstrada.Faccia(m, A(dentro, -giu), A(dentro, su), A(e, su), A(e, -giu), -a.avanti);
            if (capoB) Superstrada.Faccia(m, B(dentro, -giu), B(dentro, su), B(e, su), B(e, -giu), b.avanti);
        }

        /// <summary>Spalla: il muro sotto un capo del ponte, con il gradino su cui poggiano le travi. 'verso' = 1 se la luce è avanti.</summary>
        internal static void Spalla(MeshBuilder muro, MeshBuilder gradino, Vector2 grana, Sezione z, float verso, float mezza, float piano, float travi, float soletta)
        {
            Vector3 f = z.avanti * (0.45f * verso), l = z.r * mezza;
            float y = piano - travi;
            Muro(muro, z.c - l + f, z.c + l + f, new Vector2(-0.3f, -0.3f), new Vector2(y - 0.25f, y - 0.25f), 0f, mezza * 2f, grana, f);
            for (int k = -1; k <= 1; k += 2)
                Muro(muro, z.c + l * k, z.c + l * k + f, new Vector2(-0.3f, -0.3f), new Vector2(y - 0.25f, y - 0.25f), 0f, 0.45f, grana, l * k);
            Muro(muro, z.c - l, z.c + l, new Vector2(y - 0.1f, y - 0.1f), new Vector2(piano - soletta, piano - soletta), 0f, mezza * 2f, grana, f);
            // il cuscino in cima, che sporge appena
            Vector3 g = f * 1.25f, w = l * 1.02f, su = Vector3.up * y, giu = Vector3.up * (y - 0.25f);
            Superstrada.Faccia(gradino, z.c - w + g + giu, z.c - w + g + su, z.c + w + g + su, z.c + w + g + giu, f);
            Superstrada.Faccia(gradino, z.c - w + su, z.c - w + g + su, z.c + w + g + su, z.c + w + su, Vector3.up);
            Superstrada.Faccia(gradino, z.c - w + giu, z.c - w + g + giu, z.c + w + g + giu, z.c + w + giu, Vector3.down);
            for (int k = -1; k <= 1; k += 2)
                Superstrada.Faccia(gradino, z.c + w * k + giu, z.c + w * k + su, z.c + w * k + g + su, z.c + w * k + g + giu, l * k);
        }

        /// <summary>Qualche cespuglio sulle scarpate alte (lecci bassi, come nella macchia).</summary>
        internal static void Cespugli(PropLibrary lib, List<Sezione> sez, float[] cima, float ciglio, System.Random rng)
        {
            for (int i = 0; i + 1 < sez.Count; i++)
            {
                float h = Mathf.Min(cima[i], cima[i + 1]);
                double sorte = rng.NextDouble(), a = rng.NextDouble(), b = rng.NextDouble(), c = rng.NextDouble();
                if (h < 1.6f || sorte > 0.3) continue;
                float t = 0.25f + 0.6f * (float)a, y = t < 0.72f ? Mathf.Lerp(1f, 0.24f, t / 0.72f) : 0.24f * (1f - t) / 0.28f, k = 0.2f + 0.16f * (float)b;
                Vector3 p = sez[i].c + sez[i].r * (ciglio + Mathf.Sign(ciglio) * h * Pendenza * t) + Vector3.up * (h * y - 0.12f);
                lib.AddInstanced(c < 0.5 ? "leccio_1" : "leccio_2", Matrix4x4.TRS(p, Quaternion.Euler(0f, (float)c * 720f, 0f), new Vector3(k, k * 0.85f, k)), 350f, true);
            }
        }

        // ---- cavalcavia delle strade ----

        /// <summary>La strada sale su un terrapieno, passa sopra la superstrada (o la ferrovia) su travi di cemento e riscende.</summary>
        /// <param name="s">metri dall'inizio della linea al centro del ponte; 'mezza' = metà luce</param>
        /// <param name="doppia">è la superstrada a salire, con le sue due carreggiate</param>
        /// <param name="sotto">la via di sotto: la superstrada ha il pilone nello spartitraffico, la ferrovia ('binari') ne ha due
        /// ai lati solo se il ponte è lungo</param>
        /// <param name="manto">l'asfalto, lo stesso della strada</param>
        public static void Strada(MeshBatcher solido, MeshBatcher piano, MeshBatcher urto, PropLibrary lib, SalentoMaterials m, List<Vector3> line, float s, float mezza,
            float larga, bool doppia, List<Vector3> sotto, bool binari, System.Func<Vector3, float> posto, Material manto)
        {
            float sal = Superstrada.Salita(Superstrada.Lunga(line), s, mezza), hw = larga * 0.5f, ciglio = hw + 1f, lama = hw + 0.45f;
            float Quota(float x)
            {
                float k = Mathf.Clamp01((sal + mezza - Mathf.Abs(x - s)) / sal);
                return 0.04f + Altezza * k * k * (3f - 2f * k);
            }
            var cemento = solido.Get(m.Cemento);
            var asfalto = solido.Get(manto);
            var ghiaia = solido.Get(m.Pietrisco);
            var vernice = piano.Get(m.Faro);
            var zinco = piano.Get(m.Zinco);
            var rng = new System.Random(Mathf.RoundToInt(line[0].x + s) * 31 + Mathf.RoundToInt(line[0].z));

            var sez = new List<Sezione>();
            int luce0 = 0, luce1 = 0;
            foreach (var (da, a, parte) in new[] { (s - mezza - sal, s - mezza, 0), (s - mezza, s + mezza, 1), (s + mezza, s + mezza + sal, 2) })
            {
                var t = Superstrada.Tratto(line, da, a, 4f);
                if (parte == 1) luce0 = sez.Count - 1;
                sez.AddRange(parte == 0 ? t : t.GetRange(1, t.Count - 1));
                if (parte == 1) luce1 = sez.Count - 1;
            }
            int n = sez.Count;
            var y = new float[n];
            for (int i = 0; i < n; i++) y[i] = Quota(sez[i].s);

            // terrapieni e muri d'ala; 'muro' = tratti con il cordolo di cemento al posto della banchina
            var muro = new bool[2, n];
            foreach (bool dopo in new[] { false, true })
            {
                int i0 = dopo ? luce1 : 0, i1 = dopo ? n - 1 : luce0;
                var rampa = sez.GetRange(i0, i1 - i0 + 1);
                var alto = new float[rampa.Count];
                for (int i = 0; i < alto.Length; i++) alto[i] = y[i0 + i] - 0.04f;
                for (int l = 0; l < 2; l++)
                {
                    float c = l == 0 ? -ciglio : ciglio;
                    var cima = Fianco(solido.Get(m.Scarpata), cemento, GranaCemento, rampa, alto, c, posto, dopo, !dopo);
                    for (int i = 0; i + 1 < alto.Length; i++) muro[l, i0 + i] = alto[i] - cima[i] > 0.05f || alto[i + 1] - cima[i + 1] > 0.05f;
                    Cespugli(lib, rampa, cima, c, rng);
                }
            }
            for (int i = luce0; i < luce1; i++) muro[0, i] = muro[1, i] = true;

            for (int i = 0; i + 1 < n; i++)
            {
                Sezione a = sez[i], b = sez[i + 1];
                float ya = y[i], yb = y[i + 1];
                Piano(asfalto, a, b, -hw, hw, ya, ya, yb, yb, 0.1f);
                void Riga(float l, float mezzaRiga) => Superstrada.Faccia(vernice, a.c + a.r * (l - mezzaRiga) + Vector3.up * (ya + 0.012f), b.c + b.r * (l - mezzaRiga) + Vector3.up * (yb + 0.012f),
                    b.c + b.r * (l + mezzaRiga) + Vector3.up * (yb + 0.012f), a.c + a.r * (l + mezzaRiga) + Vector3.up * (ya + 0.012f), Vector3.up);
                for (int l = 0; l < 2; l++)
                {
                    float v = l == 0 ? -1f : 1f;
                    if (muro[l, i]) Cordolo(cemento, a, b, ya, yb, hw * v, ciglio * v, 0.14f, Soletta, i == 0 || !muro[l, i - 1], i == n - 2 || !muro[l, i + 1]);
                    else Piano(ghiaia, a, b, hw * v, ciglio * v, ya - 0.01f, ya - 0.05f, yb - 0.01f, yb - 0.05f, 0.16f);
                    Riga((hw - 0.35f) * v, 0.08f);
                    if (!doppia) continue;
                    Riga(1.25f * v, 0.08f);
                    if (i % 3 == 0) Riga(Superstrada.Asse * v, 0.08f);
                }
                if (doppia) Piano(piano.Get(m.Pietrisco), a, b, -0.95f, 0.95f, ya + 0.012f, ya + 0.012f, yb + 0.012f, yb + 0.012f, 0.16f);
                else if (i % 3 == 0) Riga(0f, 0.08f);
            }

            // guard-rail: sulla superstrada continua quello di terra, sulle altre comincia dove la scarpata è alta un metro
            Vector3 L(int i, float l) => sez[i].c + sez[i].r * l + Vector3.up * y[i];
            foreach (float l in doppia ? new[] { -lama, 0f, lama } : new[] { -lama, lama })
            {
                int i0 = 0, i1 = n - 1;
                if (!doppia)
                {
                    while (i0 < luce0 && y[i0] < 1f) i0++;
                    while (i1 > luce1 && y[i1] < 1f) i1--;
                }
                for (int i = i0; i < i1; i++)
                {
                    Superstrada.Nastro(zinco, L(i, l), L(i + 1, l), sez[i].r);
                    Superstrada.Urto(urto.Get(m.Zinco), L(i, l), L(i + 1, l), sez[i].r);
                }
                Vector3 giu = Vector3.down * 0.8f;
                if (i0 > 0) Superstrada.Nastro(zinco, L(i0 - 1, l) + giu, L(i0, l), sez[i0].r);
                if (i1 < n - 1) Superstrada.Nastro(zinco, L(i1, l), L(i1 + 1, l) + giu, sez[i1].r);
            }

            // il ponte vero: soletta, travi, spalle, rete contro il lancio di sassi
            float cielo = 0.04f + Altezza;
            int travi = Mathf.Max(3, Mathf.RoundToInt((ciglio * 2f - 1.2f) / 2.2f) + 1);
            for (int i = luce0; i < luce1; i++)
            {
                Sezione a = sez[i], b = sez[i + 1];
                Vector3 A(float l, float h) => a.c + a.r * l + Vector3.up * (cielo - h);
                Vector3 B(float l, float h) => b.c + b.r * l + Vector3.up * (cielo - h);
                Superstrada.Faccia(cemento, A(-ciglio, Soletta), B(-ciglio, Soletta), B(ciglio, Soletta), A(ciglio, Soletta), Vector3.down);
                for (int k = 0; k < travi; k++)
                {
                    float x = Mathf.Lerp(-ciglio + 0.6f, ciglio - 0.6f, k / (travi - 1f)), fondo = Soletta + Trave;
                    for (int v = -1; v <= 1; v += 2)
                        Fascia(cemento, A(x + 0.27f * v, fondo), A(x + 0.27f * v, Soletta), B(x + 0.27f * v, Soletta), B(x + 0.27f * v, fondo), a.s, b.s, a.r * v);
                    Fascia(cemento, A(x - 0.27f, fondo), A(x + 0.27f, fondo), B(x + 0.27f, fondo), B(x - 0.27f, fondo), a.s, b.s, Vector3.down);
                }
            }
            Spalla(cemento, cemento, GranaCemento, sez[luce0], 1f, ciglio, cielo, Soletta + Trave, Soletta);
            Spalla(cemento, cemento, GranaCemento, sez[luce1], -1f, ciglio, cielo, Soletta + Trave, Soletta);
            Rete(piano, m, Superstrada.Tratto(line, s - mezza, s + mezza, 2f), ciglio - 0.12f, cielo + 0.14f);
            if (sotto == null || (binari && mezza < 20f)) return;
            Sezione centro = Superstrada.Tratto(line, s, s, 100f)[0];
            Vector3 lungo = Verso(sotto, centro.c);
            float sen = Mathf.Max(0.4f, Mathf.Abs(Vector3.Dot(lungo, centro.r)));
            foreach (float x in binari ? new[] { -4.2f / sen, 4.2f / sen } : new[] { 0f })      // 4,2 m dall'asse del binario
                Pilone(solido, m, Superstrada.Tratto(line, s + x, s + x, 100f)[0].c, lungo, (ciglio - 0.3f) / sen, cielo - Soletta - Trave);
        }

        /// <summary>Rete di protezione sui due lati del ponte: paletti ogni 2 m, corrente in cima e maglie che si vedono da tutte e due le parti.</summary>
        static void Rete(MeshBatcher piano, SalentoMaterials m, List<Sezione> sez, float lato, float y)
        {
            const float Alta = 1.9f;
            var ferro = piano.Get(m.Zinco);
            var maglia = piano.Get(m.Rete);
            for (int l = -1; l <= 1; l += 2)
                for (int i = 0; i < sez.Count; i++)
                {
                    Vector3 p = sez[i].c + sez[i].r * (lato * l) + Vector3.up * y, su = Vector3.up * Alta;
                    Asta(ferro, p, p + su, 0.07f);
                    if (i + 1 == sez.Count) break;
                    Vector3 q = sez[i + 1].c + sez[i + 1].r * (lato * l) + Vector3.up * y;
                    Asta(ferro, p + su, q + su, 0.06f);
                    float u = Vector3.Distance(p, q) * 2f;
                    foreach (Vector3 verso in new[] { sez[i].r, -sez[i].r })
                        Faccia(maglia, p, p + su, q + su, q, new Vector2(0f, 0f), new Vector2(0f, Alta * 2f), new Vector2(u, Alta * 2f), new Vector2(u, 0f), verso);
                }
        }

        /// <summary>Pilone in c, in fila lungo d (la via di sotto) per 'mezzo' metri da una parte e dall'altra: colonne, la trave che le lega
        /// e lo zoccolo che le protegge.</summary>
        static void Pilone(MeshBatcher solido, SalentoMaterials m, Vector3 c, Vector3 d, float mezzo, float alto)
        {
            float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            var cemento = solido.Get(m.Cemento);
            cemento.AddBox(c + Vector3.up * (alto - 0.7f), new Vector3(1.15f, 0.7f, mezzo * 2f), yaw, true);
            int n = Mathf.Max(2, Mathf.RoundToInt((mezzo - 0.9f) * 2f / 4f) + 1);
            for (int k = 0; k < n; k++)
                cemento.AddCylinder(c + d * Mathf.Lerp(0.9f - mezzo, mezzo - 0.9f, k / (n - 1f)) + Vector3.down * 0.3f, 0.45f, alto - 0.4f, 10, -1f, false);
            cemento.AddBox(c + Vector3.down * 0.3f, new Vector3(1.2f, 1.15f, mezzo * 2f + 3f), yaw);
        }

        /// <summary>Direzione della linea nel punto più vicino a p.</summary>
        static Vector3 Verso(List<Vector3> linea, Vector3 p)
        {
            float vicino = float.MaxValue;
            Vector3 o = Vector3.forward;
            for (int i = 0; i + 1 < linea.Count; i++)
            {
                Vector3 ab = linea[i + 1] - linea[i];
                float q = (linea[i] + ab * Mathf.Clamp01(Vector3.Dot(p - linea[i], ab) / Mathf.Max(ab.sqrMagnitude, 0.001f)) - p).sqrMagnitude;
                if (q < vicino) { vicino = q; o = ab.normalized; }
            }
            return o;
        }
    }
}
