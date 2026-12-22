using System.Collections.Generic;
using UnityEngine;
using Salento.Geo;

namespace Salento.World
{
    /// <summary>
    /// Ferrovie del Sud Estremo: binari (dentro i paesi e fra un paese e l'altro), passaggi a livello e stazioni.
    /// Il percorso viene da strade.json (strada "ferrovia") e dalle vie "rail" dei paesi; si prende il treno da
    /// SalentoActivities (attività Train).
    /// </summary>
    public static class Ferrovia
    {
        // basse: le auto poggiano sul terreno, non sull'asfalto, e il passaggio a livello è un dosso di 11 cm
        const float Massicciata = 0.068f, Rotaia = 0.13f, Scartamento = 0.75f, Piano = 0.11f;
        const float Alto = 4.6f, Soletta = 0.6f;
        /// <summary>Metri di salita del binario prima di un ponte.</summary>
        public const float Rampa = 120f;
        // le misure dei disegni e dei pezzi 3D: le stesse di Tools/modelli/binario.py
        const float Larga = 3.2f, Bordo = 0.8f, Disegno = 6f, Modulo = 3f, Testa = 0.035f;
        const int Moduli = 8;
        /// <summary>Oltre questa distanza traversine, sassi ed erba in rilievo non si disegnano: resta la striscia dipinta.</summary>
        const float Vista = 70f;

        // sezioni trasversali: x = di lato, y = altezza, z = coordinata u della texture
        static readonly Vector3[] SopraGhiaia = { new Vector3(-Larga / 2, 0f, 0f), new Vector3(Larga / 2, 0f, 1f) };
        static readonly Vector3[] BordoS = { new Vector3(-Larga / 2 - Bordo, 0.02f - Massicciata, 0.5f), new Vector3(-Larga / 2, 0f, 0.005f) };
        static readonly Vector3[] BordoD = { new Vector3(Larga / 2, 0f, 0.995f), new Vector3(Larga / 2 + Bordo, 0.02f - Massicciata, 0.5f) };
        static readonly Vector3[] RotaiaS = ProfiloRotaia(-Scartamento), RotaiaD = ProfiloRotaia(Scartamento);

        static Vector3[] ProfiloRotaia(float x) => new[]
        {
            new Vector3(x - Testa, 0f, 0f), new Vector3(x - Testa, Rotaia - Massicciata, 0.25f),
            new Vector3(x + Testa, Rotaia - Massicciata, 0.75f), new Vector3(x + Testa, 0f, 1f),
        };

        /// <summary>Stende una sezione fra due punti della linea, con la texture che segue i metri del binario.</summary>
        static void Stendi(MeshBuilder mb, Superstrada.Sezione a, Superstrada.Sezione b, float ya, float yb, Vector3[] profilo)
        {
            float v = Mathf.Floor(a.s / Disegno), v0 = a.s / Disegno - v, v1 = b.s / Disegno - v;
            Vector3 A(Vector3 q) => a.c + a.r * q.x + Vector3.up * (ya + q.y);
            Vector3 B(Vector3 q) => b.c + b.r * q.x + Vector3.up * (yb + q.y);
            for (int i = 0; i + 1 < profilo.Length; i++)
                mb.QuadUV(A(profilo[i]), B(profilo[i]), B(profilo[i + 1]), A(profilo[i + 1]), profilo[i].z, profilo[i + 1].z, v0, v1);
        }

        /// <summary>Binario a terra di un paese (scali e raddoppi): massicciata, bordi, rotaie e pezzi 3D.</summary>
        /// <param name="strato">0 = la linea di corsa; gli altri stanno qualche millimetro sotto, così dove i binari si
        /// uniscono le due massicciate non sfarfallano</param>
        /// <param name="salta">dove non mettere i pezzi 3D (c'è già un altro binario)</param>
        public static void Binario(MeshBatcher b, PropLibrary lib, SalentoMaterials m, List<Vector3> linea, int strato, System.Func<Vector3, bool> salta)
        {
            float tot = Superstrada.Lunga(linea);
            Terra(b, m, Superstrada.Tratto(linea, 0f, tot, 1e6f), strato > 0 ? -0.002f - 0.003f * (strato % 4) : 0f);
            Pezzi(lib, linea, 0f, tot, null, salta, strato);
        }

        /// <param name="alto">quota del binario sul terreno a s metri dall'inizio (tratti rialzati); null = a terra</param>
        static void Terra(MeshBatcher b, SalentoMaterials m, List<Superstrada.Sezione> sez, float giu, System.Func<float, float> alto = null)
        {
            for (int i = 0; i + 1 < sez.Count; i++)
            {
                Superstrada.Sezione p = sez[i], q = sez[i + 1];
                float ya = Massicciata + (alto != null ? alto(p.s) : 0f), yb = Massicciata + (alto != null ? alto(q.s) : 0f);
                Stendi(b.Get(m.Binario), p, q, ya + giu, yb + giu, SopraGhiaia);
                Stendi(b.Get(m.BinarioBordo), p, q, ya + giu, yb + giu, BordoS);
                Stendi(b.Get(m.BinarioBordo), p, q, ya + giu, yb + giu, BordoD);
                Stendi(b.Get(m.Rotaia), p, q, ya, yb, RotaiaS);
                Stendi(b.Get(m.Rotaia), p, q, ya, yb, RotaiaD);
            }
        }

        /// <summary>Traversine, piastre, sassi e ciuffi d'erba in rilievo, un modulo ogni 3 m di linea, a caso fra otto e girati a
        /// caso: cadono sopra le traversine dipinte e si vedono solo da vicino.</summary>
        /// <param name="alto">quota del binario sul terreno a s metri dall'inizio (tratti rialzati); null = a terra</param>
        static void Pezzi(PropLibrary lib, List<Vector3> linea, float da, float a, System.Func<float, float> alto, System.Func<Vector3, bool> salta, int seme)
        {
            var rng = new System.Random(seme * 7919 + Mathf.RoundToInt(linea[0].x) * 31 + Mathf.RoundToInt(linea[0].z));
            int tratto = 0, ultimo = -1;
            float inizio = 0f, L = Vector3.Distance(linea[0], linea[1]);
            Vector3 Al(float s)     // il punto a s metri: s cresce sempre, quindi non si riparte ogni volta dall'inizio
            {
                while (s > inizio + L && tratto < linea.Count - 2)
                {
                    inizio += L;
                    tratto++;
                    L = Vector3.Distance(linea[tratto], linea[tratto + 1]);
                }
                return Vector3.LerpUnclamped(linea[tratto], linea[tratto + 1], (s - inizio) / Mathf.Max(L, 0.001f));
            }
            int k = Mathf.CeilToInt(da / Modulo);
            for (Vector3 p = Al(k * Modulo); (k + 1) * Modulo <= a; k++)
            {
                float s = (k + 0.5f) * Modulo;
                Vector3 mezzo = Al(s), q = Al(s + Modulo * 0.5f), c = (p + q) * 0.25f + mezzo * 0.5f, dir = (q - p).normalized;
                p = q;
                int n = rng.Next(alto != null ? 1 : Moduli);         // sui rialzi quello senza erba
                if (n == ultimo && alto == null) n = (n + 1) % Moduli;
                ultimo = n;
                bool giro = rng.Next(2) == 0;
                if (salta != null && salta(c)) continue;
                if (giro) dir = -dir;
                var t = Matrix4x4.TRS(c, Quaternion.Euler(0f, Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg, 0f), Vector3.one);
                // il pezzo è rigido: si inclina come il terreno per il lungo e di traverso; dove il terreno piega troppo si salta
                Vector3 z = dir * 1.2f, x = Vector3.Cross(Vector3.up, z);
                float q0 = Rilievo.Quota(c), z1 = Rilievo.Quota(c + z), z0 = Rilievo.Quota(c - z), x1 = Rilievo.Quota(c + x), x0 = Rilievo.Quota(c - x);
                if (Mathf.Abs(z1 + z0 - 2f * q0) > 0.03f || Mathf.Abs(x1 + x0 - 2f * q0) > 0.03f) continue;
                t.m12 = (z1 - z0) / 2.4f;
                t.m10 = (x1 - x0) / 2.4f;
                if (alto != null)
                {
                    t.m13 = alto(s);
                    t.m12 += (alto(s + 1f) - alto(s - 1f)) * (giro ? -0.5f : 0.5f);
                }
                lib.AddInstanced("binario_" + (alto != null ? Moduli : n + 1), t, Vista, false);
            }
        }

        /// <summary>Una linea intera di strade.json: binario a terra, rialzi dove le strade passano sotto, passaggi a livello.</summary>
        /// <param name="posto">metri liberi attorno a un punto, per le scarpate dei rialzi (Viadotti.Fianco)</param>
        public static void Linea(MeshBatcher piano, MeshBatcher solido, PropLibrary lib, SalentoMaterials m, List<Vector3> linea, List<float> incroci, List<float> rialzi,
            System.Func<Vector3, float> posto)
        {
            void ATerra(float p, float q)
            {
                Terra(piano, m, Superstrada.Tratto(linea, p, q, 1e6f), 0f);
                Pezzi(lib, linea, p, q, null, c => SuPassaggio(incroci, c), 0);
            }
            float tot = Superstrada.Lunga(linea), da = 0f;
            var luci = new List<Vector2>();
            for (int i = 0; i + 1 < rialzi.Count; i += 2) luci.Add(new Vector2(rialzi[i] - rialzi[i + 1], rialzi[i] + rialzi[i + 1]));
            luci.Sort((x, y) => x.x.CompareTo(y.x));
            for (int i = luci.Count - 1; i > 0; i--)      // due strade vicinissime: un ponte solo, senza un pilastro in mezzo alla via
                if (luci[i].x - luci[i - 1].y < 5f)
                {
                    luci[i - 1] = new Vector2(luci[i - 1].x, Mathf.Max(luci[i - 1].y, luci[i].y));
                    luci.RemoveAt(i);
                }
            for (int i = 0; i < luci.Count;)
            {
                int n = i + 1;                      // ponti vicini: il binario resta alto dall'uno all'altro
                while (n < luci.Count && luci[n].x - luci[n - 1].y < Rampa * 2f) n++;
                float a = Mathf.Max(da, luci[i].x - Rampa), z = Mathf.Min(tot, luci[n - 1].y + Rampa);
                if (a - da > 1f) ATerra(da, a);
                Rialzo(piano, solido, lib, m, linea, a, z, luci.GetRange(i, n - i), posto);
                da = z;
                i = n;
            }
            if (tot - da > 1f) ATerra(da, tot);
            for (int i = 0; i + 6 < incroci.Count; i += 7)
            {
                Vector3 p = new Vector3(incroci[i], 0f, incroci[i + 1]), u = new Vector3(incroci[i + 2], 0f, incroci[i + 3]);
                Passaggio(piano, solido, m, p, u, incroci[i + 4], incroci[i + 5], Obliquo(linea, p, u), (int)incroci[i + 6]);
            }
        }

        /// <summary>Di quanti metri si sposta il binario lungo la strada (u) per ogni metro verso la sua destra: 0 = la taglia dritta.</summary>
        static float Obliquo(List<Vector3> linea, Vector3 p, Vector3 u)
        {
            float vicino = float.MaxValue;
            Vector3 t = Vector3.Cross(Vector3.up, u);
            for (int i = 0; i + 1 < linea.Count; i++)
            {
                Vector3 ab = linea[i + 1] - linea[i];
                float q = (linea[i] + ab * Mathf.Clamp01(Vector3.Dot(p - linea[i], ab) / Mathf.Max(ab.sqrMagnitude, 0.001f)) - p).sqrMagnitude;
                if (q < vicino) { vicino = q; t = ab; }
            }
            float lato = Vector3.Dot(t, Vector3.Cross(Vector3.up, u));
            return Mathf.Abs(lato) < 0.001f ? 0f : Mathf.Clamp(Vector3.Dot(t, u) / lato, -3f, 3f);
        }

        /// <summary>Il pezzo di binario centrato in c finirebbe (anche in parte) sull'asfalto di un passaggio a livello?</summary>
        static bool SuPassaggio(List<float> incroci, Vector3 c)
        {
            for (int i = 0; i + 6 < incroci.Count; i += 7)
            {
                float dx = c.x - incroci[i], dz = c.z - incroci[i + 1], ux = incroci[i + 2], uz = incroci[i + 3];
                float lato = Mathf.Abs(dx * uz - dz * ux), sen = incroci[i + 5], cos = Mathf.Sqrt(Mathf.Max(0f, 1f - sen * sen));
                // mezza strada più mezzo ingombro del pezzo (3 m per il lungo, 4,8 di traverso) visto di sbieco
                if (dx * dx + dz * dz < 900f && lato < incroci[i + 4] * 0.5f + 0.2f + 1.5f * sen + 2.4f * cos) return true;
            }
            return false;
        }

        /// <summary>Il binario sale su un terrapieno, passa sopra le strade ('luci': da, a) su un ponte di ferro e riscende. Nei
        /// paesi, dove la scarpata non ci sta, sale fra due muri di tufo con la ringhiera.</summary>
        static void Rialzo(MeshBatcher piano, MeshBatcher solido, PropLibrary lib, SalentoMaterials m, List<Vector3> linea, float da, float a, List<Vector2> luci,
            System.Func<Vector3, float> posto)
        {
            const float ciglio = 2.6f, dentro = 2.1f;
            float Quota(float s)
            {
                float k = Mathf.Clamp01(Mathf.Min(s - da, a - s) / Rampa);
                return Alto * k * k * (3f - 2f * k);
            }
            var tufo = solido.Get(m.Tufo);
            var terra = solido.Get(m.Scarpata);
            var rng = new System.Random(Mathf.RoundToInt(linea[0].x + da));

            void Terrapieno(float p, float q, bool spallaA, bool spallaB)
            {
                var sez = Superstrada.Tratto(linea, p, q, 4f);
                var alto = sez.ConvertAll(z => Quota(z.s)).ToArray();
                Terra(piano, m, sez, 0f, Quota);
                for (int i = 0; i + 1 < sez.Count; i++)
                {
                    Vector3 A(float l) => sez[i].c + sez[i].r * l + Vector3.up * alto[i];
                    Vector3 B(float l) => sez[i + 1].c + sez[i + 1].r * l + Vector3.up * alto[i + 1];
                    Vector2 ta = new Vector2(alto[i], 0f), tb = new Vector2(alto[i + 1], 0f);
                    Viadotti.Faccia(terra, A(-ciglio), B(-ciglio), B(ciglio), A(ciglio), ta, tb, tb, ta, Vector3.up);
                }
                for (int l = -1; l <= 1; l += 2)
                {
                    var cima = Viadotti.Fianco(terra, tufo, Viadotti.GranaTufo, sez, alto, ciglio * l, posto, spallaA, spallaB);
                    Viadotti.Cespugli(lib, sez, cima, ciglio * l, rng);
                    bool Muro(int i) => i >= 0 && i + 1 < sez.Count && (alto[i] - cima[i] > 0.05f || alto[i + 1] - cima[i + 1] > 0.05f);
                    for (int i = 0; i + 1 < sez.Count; i++)
                    {
                        if (!Muro(i)) continue;
                        Superstrada.Sezione u = sez[i], v = sez[i + 1];
                        Viadotti.Cordolo(solido.Get(m.Cordolo), u, v, alto[i], alto[i + 1], dentro * l, ciglio * l, 0.2f, 0.12f, !Muro(i - 1), !Muro(i + 1));
                        if (Mathf.Min(alto[i], alto[i + 1]) < 1f) continue;
                        Vector3 g = u.c + u.r * (ciglio * l) + Vector3.up * (alto[i] + 0.2f), h = v.c + v.r * (ciglio * l) + Vector3.up * (alto[i + 1] + 0.2f);
                        Ringhiera(piano.Get(m.PonteFerro), g, h);
                        // lesene di rinforzo sul muro, una ogni quattro sezioni
                        if (i % 4 == 2 && alto[i] - cima[i] > 1.2f)
                            tufo.AddBox(u.c + u.r * ((ciglio + 0.02f) * l) + Vector3.down * 0.3f, new Vector3(0.34f, alto[i] + 0.18f, 0.7f), Mathf.Atan2(u.avanti.x, u.avanti.z) * Mathf.Rad2Deg);
                    }
                }
            }

            float s1 = da;
            bool dopoPonte = false;
            foreach (var l in luci)
            {
                if (l.x - s1 > 0.1f) Terrapieno(s1, l.x, dopoPonte, true);
                Travata(piano, solido, m, Superstrada.Tratto(linea, l.x, l.y, 1.5f), Quota);
                dopoPonte = true;
                s1 = l.y;
            }
            if (a - s1 > 0.1f) Terrapieno(s1, a, dopoPonte, false);
            Pezzi(lib, linea, da, a, Quota, null, 1);
        }

        /// <summary>Ringhiera di ferro: paletti ogni 2 m e due correnti.</summary>
        static void Ringhiera(MeshBuilder ferro, Vector3 p, Vector3 q)
        {
            Vector3 su = Vector3.up * 0.95f, mezzo = (p + q) * 0.5f;
            Viadotti.Asta(ferro, p, p + su, 0.06f);
            Viadotti.Asta(ferro, mezzo, mezzo + su, 0.06f);
            Viadotti.Asta(ferro, p + su, q + su, 0.06f);
            Viadotti.Asta(ferro, p + su * 0.55f, q + su * 0.55f, 0.04f);
        }

        /// <summary>Ponte di ferro: due travi chiodate ai lati del binario, traverse sotto e spalle di tufo.</summary>
        static void Travata(MeshBatcher piano, MeshBatcher solido, SalentoMaterials m, List<Superstrada.Sezione> sez, System.Func<float, float> quota)
        {
            const float x = 2.2f, su = 0.8f, ala = 0.17f;
            var ferro = solido.Get(m.PonteFerro);
            var sopra = new[] { new Vector3(-x, 0f, 0.5f - x / Larga), new Vector3(x, 0f, 0.5f + x / Larga) };   // il disegno della ghiaia continua oltre i lati
            for (int i = 0; i + 1 < sez.Count; i++)
            {
                Superstrada.Sezione a = sez[i], b = sez[i + 1];
                float ya = quota(a.s) + Massicciata, yb = quota(b.s) + Massicciata, u0 = (a.s - sez[0].s) * 0.5f, u1 = (b.s - sez[0].s) * 0.5f;
                Vector3 A(float l, float y) => a.c + a.r * l + Vector3.up * (ya + y);
                Vector3 B(float l, float y) => b.c + b.r * l + Vector3.up * (yb + y);
                Stendi(solido.Get(m.Binario), a, b, ya, yb, sopra);
                Stendi(piano.Get(m.Rotaia), a, b, ya, yb, RotaiaS);
                Stendi(piano.Get(m.Rotaia), a, b, ya, yb, RotaiaD);
                Superstrada.Faccia(ferro, A(-x, -0.3f), B(-x, -0.3f), B(x, -0.3f), A(x, -0.3f), Vector3.down);
                for (int l = -1; l <= 1; l += 2)
                {
                    float f = (x + 0.03f) * l, d = (x - 0.03f) * l, e = (x + ala) * l, h = (x - ala) * l;
                    // l'anima della trave, fuori e dentro, con le ali in alto e in basso
                    Viadotti.Faccia(ferro, A(f, -Soletta), A(f, su), B(f, su), B(f, -Soletta), new Vector2(u0, 0f), new Vector2(u0, 1f), new Vector2(u1, 1f), new Vector2(u1, 0f), a.r * l);
                    Viadotti.Faccia(ferro, A(d, 0f), A(d, su), B(d, su), B(d, 0f), new Vector2(u0, 0.43f), new Vector2(u0, 1f), new Vector2(u1, 1f), new Vector2(u1, 0.43f), a.r * -l);
                    foreach (var (giuAla, suAla) in new[] { (-Soletta, 0.05f - Soletta), (su - 0.05f, su) })
                    {
                        Superstrada.Faccia(ferro, A(h, suAla), A(e, suAla), B(e, suAla), B(h, suAla), Vector3.up);
                        Superstrada.Faccia(ferro, A(h, giuAla), A(e, giuAla), B(e, giuAla), B(h, giuAla), Vector3.down);
                        Superstrada.Faccia(ferro, A(e, giuAla), A(e, suAla), B(e, suAla), B(e, giuAla), a.r * l);
                        Superstrada.Faccia(ferro, A(h, giuAla), A(h, suAla), B(h, suAla), B(h, giuAla), a.r * -l);
                    }
                    // costole di rinforzo: una lamina per sezione, vista da avanti e da dietro
                    foreach (float lato in new[] { e, h })
                        foreach (int v in new[] { -1, 1 })
                            Superstrada.Faccia(ferro, A(lato, lato == e ? -Soletta : 0f), A(lato, su), A(x * l, su), A(x * l, lato == e ? -Soletta : 0f), a.avanti * v);
                }
                if (i == 0) continue;
                // traversa sotto il binario
                Vector3 t = a.avanti * 0.1f;
                Superstrada.Faccia(ferro, A(-x, 0.06f - Soletta) - t, A(-x, 0.06f - Soletta) + t, A(x, 0.06f - Soletta) + t, A(x, 0.06f - Soletta) - t, Vector3.down);
                foreach (int v in new[] { -1, 1 })
                    Superstrada.Faccia(ferro, A(-x, 0.06f - Soletta) + t * v, A(-x, -0.3f) + t * v, A(x, -0.3f) + t * v, A(x, 0.06f - Soletta) + t * v, a.avanti * v);
            }
            foreach (int v in new[] { 1, -1 })
            {
                var z = sez[v > 0 ? 0 : sez.Count - 1];
                Viadotti.Spalla(solido.Get(m.Tufo), solido.Get(m.Cordolo), Viadotti.GranaTufo, z, v, 2.6f, quota(z.s) + Massicciata, Soletta, 0.1f);
            }
        }

        /// <summary>Passaggio a livello: dosso d'asfalto a filo delle rotaie e, sulle vie vere, croce, luci e sbarre (alzate).</summary>
        static void Passaggio(MeshBatcher piano, MeshBatcher solido, SalentoMaterials m, Vector3 p, Vector3 u, float larga, float sen, float obliquo, int tipo)
        {
            Vector3 r = Vector3.Cross(Vector3.up, u);
            float h = larga * 0.5f, mezzo = 1.9f / sen;
            Vector3 P(float s, float l, float y) => p + u * s + r * l + Vector3.up * y;
            Vector3 D(float s, float l, float y) => P(s + l * obliquo, l, y);       // il dosso segue il binario anche di sbieco
            var asfalto = solido.Get(m.Asfalto);
            foreach (var (a, ya, b, yb) in new[] { (-mezzo - 1.2f, 0.03f, -mezzo, Piano), (-mezzo, Piano, mezzo, Piano), (mezzo, Piano, mezzo + 1.2f, 0.03f) })
                Superstrada.Faccia(asfalto, D(a, -h, ya), D(b, -h, yb), D(b, h, yb), D(a, h, ya), Vector3.up);
            if (tipo == 0) return;
            float ferma = mezzo + 2.2f + Mathf.Clamp(-(h + 0.8f) * obliquo, 0f, 14f);     // ci si ferma prima, se il binario arriva di sbieco verso di noi
            for (int s = -1; s <= 1; s += 2)
            {
                Superstrada.Faccia(piano.Get(m.Faro), P(-s * (ferma + 0.4f), s > 0 ? 0f : -h + 0.2f, 0.06f), P(-s * ferma, s > 0 ? 0f : -h + 0.2f, 0.06f),
                    P(-s * ferma, s > 0 ? h - 0.2f : 0f, 0.06f), P(-s * (ferma + 0.4f), s > 0 ? h - 0.2f : 0f, 0.06f), Vector3.up);     // linea d'arresto
                Vector3 c = P(-s * ferma, s * (h + 0.8f), 0f);
                float yaw = Mathf.Atan2(u.x * s, u.z * s) * Mathf.Rad2Deg;
                Croce(piano, m, c, yaw);
                if (tipo < 2) continue;
                Quaternion q = Quaternion.Euler(0f, yaw, 0f);
                for (int l = -1; l <= 1; l += 2) piano.Get(m.Tenda).AddBox(c + q * new Vector3(0.2f * l, 1.75f, -0.1f), new Vector3(0.22f, 0.22f, 0.12f), yaw);
                Vector3 g = c + q * new Vector3(0f, 0f, 0.7f);
                solido.Get(m.Cordolo).AddBox(g, new Vector3(0.45f, 1.1f, 0.45f), yaw);
                int fasce = Mathf.CeilToInt(Mathf.Min(larga, 7f) / 0.8f);
                for (int k = 0; k < fasce; k++)      // la sbarra dritta in aria, a fasce
                    piano.Get(k % 2 == 0 ? m.Tenda : m.Calce).AddCylinder(g + Vector3.up * (1f + k * 0.8f), 0.05f, 0.8f, 5);
            }
        }

        /// <summary>Croce di Sant'Andrea, rivolta verso chi arriva.</summary>
        static void Croce(MeshBatcher b, SalentoMaterials m, Vector3 p, float yaw)
        {
            b.Get(m.Ferro).AddCylinder(p, 0.05f, 2.9f, 6);
            Quaternion r = Quaternion.Euler(0f, yaw, 0f);
            foreach (float g in new[] { -32f, 32f })
            {
                Quaternion q = r * Quaternion.Euler(0f, 0f, g);
                for (int k = -2; k < 2; k++)      // braccia a fasce: rosse in punta, bianche al centro
                {
                    float x0 = k * 0.3f, x1 = x0 + 0.3f;
                    var mb = b.Get(k == -2 || k == 1 ? m.Tenda : m.Calce);
                    Vector3 c = p + Vector3.up * 2.55f - r * Vector3.forward * 0.07f;
                    Vector3 A = c + q * new Vector3(x0, -0.07f, 0f), B = c + q * new Vector3(x0, 0.07f, 0f), C = c + q * new Vector3(x1, 0.07f, 0f), D = c + q * new Vector3(x1, -0.07f, 0f);
                    mb.AddQuad(A, B, C, D);
                    b.Get(m.Ferro).AddQuad(D, C, B, A);
                }
            }
        }

        // ---- scali e stazioni ----

        /// <summary>Tronchino in fondo a un binario di servizio: due montanti fatti con pezzi di rotaia, i puntoni dietro e la traversa
        /// a fasce coi due respingenti.</summary>
        /// <param name="p">dove finiscono le rotaie</param>
        /// <param name="verso">da che parte finisce il binario, in gradi</param>
        public static void Paraurti(MeshBatcher b, SalentoMaterials m, Vector3 p, float verso)
        {
            const float z = -1.5f, larga = 2.52f;
            const int fasce = 6;
            Quaternion q = Quaternion.Euler(0f, verso, 0f);
            Vector3 P(float x, float y, float l) => p + q * new Vector3(x, y, l);
            var ferro = b.Get(m.Ferro);
            for (int s = -1; s <= 1; s += 2)
            {
                float x = Scartamento * s;
                Viadotti.Asta(ferro, P(x, -0.1f, z), P(x, 1.32f, z), 0.15f);
                Viadotti.Asta(ferro, P(x, 1.15f, z), P(x, Rotaia, -0.15f), 0.12f);
                ferro.AddBox(P(0.875f * s, 0.95f, z - 0.3f), new Vector3(0.36f, 0.34f, 0.18f), verso, true);
            }
            for (int k = 0; k < fasce; k++)
                b.Get(k % 2 == 0 ? m.Tenda : m.Calce).AddBox(P(larga * ((k + 0.5f) / fasce - 0.5f), 0.95f, z - 0.14f), new Vector3(larga / fasce, 0.34f, 0.14f), verso, true);
        }

        /// <summary>Altezza delle banchine: la stessa del modello della stazione (Modelli/stazione.py).</summary>
        public const float AltoMarciapiede = 0.28f;

        /// <summary>Banchina rialzata fra due binari, dal suo contorno: lastre, ciglio di pietra chiara e riga gialla sui lati lunghi.</summary>
        public static void Marciapiede(MeshBatcher b, SalentoMaterials m, List<Vector3> bordo)
        {
            var pts = new List<Vector3>(bordo);
            if (pts.Count > 3 && (pts[0] - pts[pts.Count - 1]).sqrMagnitude < 0.01f) pts.RemoveAt(pts.Count - 1);
            float area = 0f;
            for (int i = 0; i < pts.Count; i++)
            {
                Vector3 p = pts[i], q = pts[(i + 1) % pts.Count];
                area += p.x * q.z - q.x * p.z;
            }
            OsmTownBuilder.Flat(b.Get(m.Lastrico), pts, AltoMarciapiede);
            for (int i = 0; i < pts.Count; i++)
            {
                Vector3 p = pts[i], q = pts[(i + 1) % pts.Count], d = (q - p).normalized;
                Vector3 fuori = new Vector3(d.z, 0f, -d.x) * Mathf.Sign(area), su = Vector3.up * AltoMarciapiede;
                Superstrada.Faccia(b.Get(m.Cordolo), p + Vector3.down * 0.3f, p + su, q + su, q + Vector3.down * 0.3f, fuori);
                if ((q - p).sqrMagnitude < 64f) continue;
                void Riga(Material mat, float da, float a, float y) =>
                    Superstrada.Faccia(b.Get(mat), p - fuori * da + Vector3.up * y, p - fuori * a + Vector3.up * y, q - fuori * a + Vector3.up * y, q - fuori * da + Vector3.up * y, Vector3.up);
                Riga(m.Cordolo, 0f, 0.45f, AltoMarciapiede + 0.01f);
                Riga(m.RigaGialla, 0.6f, 0.75f, AltoMarciapiede + 0.01f);
            }
        }

        public static bool EStazione(PoiData poi) => poi.landmark == "stazione";

        /// <summary>Punto sulla banchina (coordinate del luogo: x = destra, z = dietro la facciata) dove si prende il treno.</summary>
        public static Vector3 Banchina(PoiData poi) => new Vector3(0f, 0f, string.IsNullOrEmpty(poi.modello) ? 17f : poi.modello == "stazione" ? 6.6f : 8.2f);

        /// <summary>Nome del paese sui cartelli (solo la stazione uguale per tutti) e automotrice ferma al binario.</summary>
        public static void Stazione(SalentoWorld world, PoiData poi, Vector3 p, Quaternion r)
        {
            bool comune = !string.IsNullOrEmpty(poi.modello);
            var treno = Resources.Load<GameObject>("Salento/Landmarks/treno");
            if (treno != null)      // a Galatina il binario del modello è storto di 10,5 gradi rispetto al piazzale
                Object.Instantiate(treno, Rilievo.A(p + r * (comune ? new Vector3(-3f, 0f, 12f) : new Vector3(-4.65f, 0f, 20.02f))) + Vector3.up * Rotaia,
                    r * Quaternion.Euler(0f, comune ? 0f : -10.48f, 0f), world.BuildParent).name = "Automotrice";
            if (poi.modello != "stazione") return;      // Galatina e Lecce hanno i cartelli nel modello
            var nome = world.Data.towns.Find(t => t.id == poi.town)?.name ?? poi.name;
            var root = new GameObject("Cartelli " + poi.name).transform;
            root.SetParent(world.BuildParent, false);
            root.SetPositionAndRotation(Rilievo.A(p), r);
            // scritta leggibile da chi sta dalla parte di -z; 'giro' la volta verso i binari
            void Scritta(float x, float y, float z, bool giro, float alta)
            {
                var t = LandmarkBuilder.Text(root, nome.ToUpperInvariant(), new Vector3(x, y, z), alta * Mathf.Min(1f, 13f / nome.Length), Color.white);
                if (t != null && giro) t.localRotation = Quaternion.Euler(0f, 180f, 0f);
            }
            Scritta(0f, 4.88f, -4.17f, false, 0.05f);
            Scritta(0f, 4.88f, 4.17f, true, 0.05f);
            for (int s = -1; s <= 1; s += 2)
            {
                Scritta(s * 17f, 2.52f, 5.55f, false, 0.033f);
                Scritta(s * 17f, 2.52f, 5.69f, true, 0.033f);
            }
        }
    }
}
