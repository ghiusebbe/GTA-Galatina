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
        // basse: le auto poggiano sul terreno, non sull'asfalto, e il passaggio a livello è un dosso di 10 cm
        const float Massicciata = 0.062f, Rotaia = 0.11f, Scartamento = 0.72f, Piano = 0.1f;
        const float Alto = 4.6f, Soletta = 0.6f, Rampa = 120f;

        /// <summary>Massicciata, traversine e rotaie a terra.</summary>
        public static void Binario(MeshBatcher b, SalentoMaterials m, List<Vector3> linea)
        {
            b.Get(m.Pietrisco).AddRibbon(linea, 3.4f, Massicciata, false, 0.08f);
            b.Get(m.Tronco).AddDashes(linea, 0f, 2.4f, Massicciata + 0.01f, 0.26f, 0.64f);
            foreach (float l in new[] { -Scartamento, Scartamento })
                b.Get(m.Ferro).AddRibbon(Superstrada.Accanto(linea, l), 0.09f, Rotaia, false, 0.08f);
        }

        /// <summary>Una linea intera di strade.json: binario a terra, rialzi dove le strade passano sotto, passaggi a livello.</summary>
        public static void Linea(MeshBatcher piano, MeshBatcher solido, SalentoMaterials m, List<Vector3> linea, List<float> incroci, List<float> rialzi)
        {
            float tot = Superstrada.Lunga(linea), da = 0f;
            var luci = new List<Vector2>();
            for (int i = 0; i + 1 < rialzi.Count; i += 2) luci.Add(new Vector2(rialzi[i] - rialzi[i + 1], rialzi[i] + rialzi[i + 1]));
            luci.Sort((x, y) => x.x.CompareTo(y.x));
            for (int i = 0; i < luci.Count;)
            {
                int n = i + 1;                      // ponti vicini: il binario resta alto dall'uno all'altro
                while (n < luci.Count && luci[n].x - luci[n - 1].y < Rampa * 2f) n++;
                float a = Mathf.Max(da, luci[i].x - Rampa), z = Mathf.Min(tot, luci[n - 1].y + Rampa);
                if (a - da > 1f) Binario(piano, m, Superstrada.Tratto(linea, da, a, 1e6f).ConvertAll(q => q.c));
                Rialzo(piano, solido, m, linea, a, z, luci.GetRange(i, n - i));
                da = z;
                i = n;
            }
            if (tot - da > 1f) Binario(piano, m, Superstrada.Tratto(linea, da, tot, 1e6f).ConvertAll(q => q.c));
            for (int i = 0; i + 6 < incroci.Count; i += 7)
                Passaggio(piano, solido, m, new Vector3(incroci[i], 0f, incroci[i + 1]), new Vector3(incroci[i + 2], 0f, incroci[i + 3]), incroci[i + 4], incroci[i + 5], (int)incroci[i + 6]);
        }

        /// <summary>Il binario sale fra due muri, passa sopra le strade ('luci': da, a) e riscende.</summary>
        static void Rialzo(MeshBatcher piano, MeshBatcher solido, SalentoMaterials m, List<Vector3> linea, float da, float a, List<Vector2> luci)
        {
            const float hw = 2f, bordo = 0.3f;
            float Quota(float s)
            {
                float k = Mathf.Clamp01(Mathf.Min(s - da, a - s) / Rampa);
                return Alto * k * k * (3f - 2f * k);
            }
            var muro = solido.Get(m.Cordolo);
            void Pezzo(float p, float q, bool luce)
            {
                var sez = Superstrada.Tratto(linea, p, q, 4f);
                float s0 = p;
                for (int i = 0; i + 1 < sez.Count; i++)
                {
                    var u = sez[i]; var v = sez[i + 1];
                    float L = Vector3.Distance(u.c, v.c), ya = Quota(s0) + Massicciata, yb = Quota(s0 + L) + Massicciata;
                    s0 += L;
                    Vector3 A(float l, float y) => u.c + u.r * l + Vector3.up * (ya + y);
                    Vector3 B(float l, float y) => v.c + v.r * l + Vector3.up * (yb + y);
                    Vector3 Terra(Vector3 x) => new Vector3(x.x, -0.3f, x.z);
                    Superstrada.Faccia(solido.Get(m.Pietrisco), A(-hw, 0f), B(-hw, 0f), B(hw, 0f), A(hw, 0f), Vector3.up);
                    for (int l = -1; l <= 1; l += 2)
                    {
                        float n = hw * l, e = (hw + bordo) * l, r = Scartamento * l;
                        Superstrada.Faccia(muro, A(n, 0f), A(n, 0.2f), B(n, 0.2f), B(n, 0f), -u.r * l);
                        Superstrada.Faccia(muro, A(n, 0.2f), A(e, 0.2f), B(e, 0.2f), B(n, 0.2f), Vector3.up);
                        Superstrada.Faccia(muro, luce ? A(e, -Soletta) : Terra(A(e, 0f)), A(e, 0.2f), B(e, 0.2f), luce ? B(e, -Soletta) : Terra(B(e, 0f)), u.r * l);
                        Superstrada.Faccia(piano.Get(m.Ferro), A(r - 0.045f, Rotaia - Massicciata), B(r - 0.045f, Rotaia - Massicciata), B(r + 0.045f, Rotaia - Massicciata), A(r + 0.045f, Rotaia - Massicciata), Vector3.up);
                    }
                    if (luce) Superstrada.Faccia(muro, A(-hw - bordo, -Soletta), B(-hw - bordo, -Soletta), B(hw + bordo, -Soletta), A(hw + bordo, -Soletta), Vector3.down);
                    int t = Mathf.Max(1, Mathf.RoundToInt(L / 0.9f));
                    for (int k = 0; k < t; k++)
                    {
                        float f = (k + 0.5f) / t, g = 0.13f / L;
                        Superstrada.Faccia(piano.Get(m.Tronco), Vector3.Lerp(A(-1.2f, 0.01f), B(-1.2f, 0.01f), f - g), Vector3.Lerp(A(-1.2f, 0.01f), B(-1.2f, 0.01f), f + g),
                            Vector3.Lerp(A(1.2f, 0.01f), B(1.2f, 0.01f), f + g), Vector3.Lerp(A(1.2f, 0.01f), B(1.2f, 0.01f), f - g), Vector3.up);
                    }
                }
                if (!luce) return;
                foreach (bool fine in new[] { false, true })          // le spalle sotto i due capi
                {
                    var z = sez[fine ? sez.Count - 1 : 0];
                    Vector3 l = z.r * (hw + bordo), su = Vector3.up * (Quota(fine ? q : p) + Massicciata - Soletta), giu = Vector3.up * -0.3f;
                    Superstrada.Faccia(muro, z.c - l + giu, z.c - l + su, z.c + l + su, z.c + l + giu, z.avanti * (fine ? -1f : 1f));
                }
            }
            float s1 = da;
            foreach (var l in luci)
            {
                float x = Mathf.Max(l.x, s1);       // due ponti che si toccano
                if (x - s1 > 0.1f) Pezzo(s1, x, false);
                if (l.y - x > 0.1f) Pezzo(x, l.y, true);
                s1 = Mathf.Max(s1, l.y);
            }
            if (a - s1 > 0.1f) Pezzo(s1, a, false);
        }

        /// <summary>Passaggio a livello: dosso d'asfalto a filo delle rotaie e, sulle vie vere, croce, luci e sbarre (alzate).</summary>
        static void Passaggio(MeshBatcher piano, MeshBatcher solido, SalentoMaterials m, Vector3 p, Vector3 u, float larga, float sen, int tipo)
        {
            Vector3 r = Vector3.Cross(Vector3.up, u);
            float h = larga * 0.5f, mezzo = 1.9f / sen;
            Vector3 P(float s, float l, float y) => p + u * s + r * l + Vector3.up * y;
            var asfalto = solido.Get(m.Asfalto);
            foreach (var (a, ya, b, yb) in new[] { (-mezzo - 1.2f, 0.03f, -mezzo, Piano), (-mezzo, Piano, mezzo, Piano), (mezzo, Piano, mezzo + 1.2f, 0.03f) })
                Superstrada.Faccia(asfalto, P(a, -h, ya), P(b, -h, yb), P(b, h, yb), P(a, h, ya), Vector3.up);
            if (tipo == 0) return;
            for (int s = -1; s <= 1; s += 2)
            {
                Superstrada.Faccia(piano.Get(m.Faro), P(-s * (mezzo + 2.6f), s > 0 ? 0f : -h + 0.2f, 0.06f), P(-s * (mezzo + 2.2f), s > 0 ? 0f : -h + 0.2f, 0.06f),
                    P(-s * (mezzo + 2.2f), s > 0 ? h - 0.2f : 0f, 0.06f), P(-s * (mezzo + 2.6f), s > 0 ? h - 0.2f : 0f, 0.06f), Vector3.up);     // linea d'arresto
                Vector3 c = P(-s * (mezzo + 2.2f), s * (h + 0.8f), 0f);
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

        // ---- stazioni ----

        public static bool EStazione(PoiData poi) => poi.landmark == "stazione";

        /// <summary>Punto sulla banchina (coordinate del luogo: x = destra, z = dietro la facciata) dove si prende il treno.</summary>
        public static Vector3 Banchina(PoiData poi) => string.IsNullOrEmpty(poi.modello) ? new Vector3(0f, 0f, 17f) : new Vector3(0f, 0f, 6.6f);

        /// <summary>Nome del paese sui cartelli (solo la stazione uguale per tutti) e automotrice ferma al binario.</summary>
        public static void Stazione(SalentoWorld world, PoiData poi, Vector3 p, Quaternion r)
        {
            bool comune = !string.IsNullOrEmpty(poi.modello);
            var treno = Resources.Load<GameObject>("Salento/Landmarks/treno");
            if (treno != null)      // a Galatina il binario del modello è storto di 10,5 gradi rispetto al piazzale
                Object.Instantiate(treno, Rilievo.A(p + r * (comune ? new Vector3(-3f, 0f, 12f) : new Vector3(-4.65f, 0f, 20.02f))) + Vector3.up * Rotaia,
                    r * Quaternion.Euler(0f, comune ? 0f : -10.48f, 0f), world.BuildParent).name = "Automotrice";
            if (!comune) return;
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
