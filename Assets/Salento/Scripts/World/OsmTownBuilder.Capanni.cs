using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Capanni, garage, chioschi e stanzini in fondo al cortile: circa 5.000 in tutti i paesi. OpenStreetMap ne dà la pianta ma
    /// quasi mai l'altezza, e prima il gioco li faceva come le case, anche a tre piani, col portale e il cornicione. Qui sono un
    /// piano solo: quattro muri, una porta (o la basculante di un garage) sul lato libero, tetto piano o a falde.
    /// </summary>
    public static partial class OsmTownBuilder
    {
        static readonly HashSet<string> s_capanni = new HashSet<string>
        {
            "shed", "hut", "kiosk", "garage", "garages", "service", "ruins", "greenhouse", "tent", "allotment_house", "farm_auxiliary", "pajaru"
        };

        /// <summary>Un capanno: senza altezza né piani nei dati, e di un tipo piccolo per natura, oppure una casa sotto i 25 m²
        /// (uno stanzino). Dove l'altezza è misurata decide quella.</summary>
        static bool Capanno(OsmBuilding b, float area) =>
            b.height <= 0 && b.levels <= 0 && (s_capanni.Contains(b.kind) || area < 25f && (b.kind == "yes" || b.kind == "dbt" || b.kind == "residential"));

        /// <summary>Da 2,3 m per uno stanzino a 4 m per una rimessa; caso fra 0 e 1.</summary>
        static float AltezzaCapanno(float area, float caso) =>
            area < 15f ? 2.3f + 0.3f * caso : area < 40f ? 2.45f + 0.4f * caso : area < 100f ? 2.8f + 0.5f * caso : 3.4f + 0.6f * caso;

        static void BuildCapanno(MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, List<Vector3> pianta, float height, bool historic,
            SalentoMaterials.BuildingStyle[] stili, System.Random rng, string tipo, List<Vector2> porte, bool[] comuni,
            List<(Vector2 min, Vector2 max, List<Vector2> poly)> sagome)
        {
            var poly = new List<Vector2>(pianta.Count);
            foreach (var p in pianta) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                pianta = pianta.GetRange(0, pianta.Count - 1);
            }
            int n = pianta.Count;
            if (n < 3) return;
            float area = Mathf.Abs(PolygonUtil.SignedArea(poly));
            bool ccw = PolygonUtil.SignedArea(poly) > 0;
            Riquadro(poly, out var pmin, out var pmax, out var centro);
            bool serra = tipo == "greenhouse" || tipo == "tent";

            // il muro: di solito l'intonaco delle case del paese, se no tufo a vista, blocchi di cemento o lamiera
            Material muro;
            double caso = rng.NextDouble();
            if (serra) muro = mats.Get("capanno_telo", new Color(0.84f, 0.87f, 0.82f), 0.25f);
            else if (tipo == "pajaru" || tipo == "ruins" || caso < 0.22) muro = mats.Tufo;
            else if (!historic && caso < 0.32) muro = mats.Cemento;
            else if (!historic && caso < 0.42) muro = mats.Lamiera(rng.Next(4));
            else
            {
                var intonaci = new List<Material>();
                foreach (var s in stili) if (s.Storico == historic && string.IsNullOrEmpty(s.Zona) && s.Plain != null) intonaci.Add(s.Plain);
                muro = intonaci.Count > 0 ? intonaci[rng.Next(intonaci.Count)] : mats.Calce;
            }

            var vicini = new List<List<Vector2>>();
            foreach (var s in sagome)
                if (s.min.x < pmax.x + 2f && s.max.x > pmin.x - 2f && s.min.y < pmax.y + 2f && s.max.y > pmin.y - 2f
                    && !PolygonUtil.Contains(s.poly, centro)) vicini.Add(s.poly);
            bool Libero(Vector3 p, Vector3 fuori)
            {
                for (float d = 0.4f; d <= 1.3f; d += 0.4f)
                {
                    var q = new Vector2(p.x + fuori.x * d, p.z + fuori.z * d);
                    if (PolygonUtil.Contains(poly, q)) return false;
                    foreach (var v in vicini) if (PolygonUtil.Contains(v, q)) return false;
                }
                return true;
            }

            float quota = Rilievo.QuotaCasa(pianta);
            bool ancorato = MeshBatcher.Ancorato;
            float Vuoto(Vector3 p) => ancorato ? Mathf.Max(0f, quota - Rilievo.Quota(p.x, p.z)) : 0f;

            // muri, e intanto i due lati liberi più lunghi: uno per la porta, l'altro per la finestrella
            var mb = buildings.Get(muro);
            int porta = -1, finestra = -1;
            var lati = new (Vector3 a, Vector3 b, float len, Vector3 fuori)[n];
            for (int i = 0; i < n; i++)
            {
                Vector3 a = pianta[i], b = pianta[(i + 1) % n];
                if (!ccw) { var t = a; a = b; b = t; }
                float len = (b - a).magnitude;
                if (len < 0.05f) continue;
                Vector3 fuori = Vector3.Cross(Vector3.up, (b - a) / len).normalized, su = Vector3.up * height;
                lati[i] = (a, b, len, fuori);
                float u = Casa(a);
                mb.QuadUV(a, a + su, b + su, b, u, u + len * 0.25f, 0f, height * 0.25f);
                int k = mb.uvs.Count;                         // il piede segue il terreno senza stirare il disegno
                mb.uvs[k - 4] = new Vector2(u, -Vuoto(a) * 0.25f);
                mb.uvs[k - 1] = new Vector2(u + len * 0.25f, -Vuoto(b) * 0.25f);
                if (len < 1.2f || comuni != null && comuni[i] || !Libero((a + b) * 0.5f, fuori)) continue;
                if (porta < 0 || len > lati[porta].len) { finestra = porta; porta = i; }
                else if (finestra < 0 || len > lati[finestra].len) finestra = i;
            }

            if (porta >= 0 && !serra && tipo != "ruins")
            {
                var (a, b, len, fuori) = lati[porta];
                float yaw = Mathf.Atan2(fuori.x, fuori.z) * Mathf.Rad2Deg;
                bool garage = area >= 13f && len >= 3.2f && (tipo == "garage" || tipo == "garages" || rng.NextDouble() < (area < 40f ? 0.45 : 0.75));
                float largo = garage ? 2.5f : 0.9f, alto = garage ? 2.1f : 1.95f;
                // una rimessa lunga ha più basculanti in fila, una ogni 5 m; una porta sola sta un po' di lato
                int quante = garage ? Mathf.Clamp(Mathf.FloorToInt(len / 5f), 1, 4) : 1;
                float gioco = Mathf.Max(0f, 1f - (largo + 0.5f) * quante / len) / quante, sposta = ((float)rng.NextDouble() - 0.5f) * gioco;
                double tinta = rng.NextDouble();
                var anta = garage || tinta < 0.35 ? mats.Lamiera(rng.Next(4)) : tinta < 0.6 ? mats.Infisso : mats.Get("capanno_legno", new Color(0.40f, 0.29f, 0.19f));
                for (int k = 0; k < quante; k++)
                {
                    Vector3 c = Vector3.Lerp(a, b, (k + 0.5f) / quante + sposta);
                    if (!Libero(c, fuori)) continue;
                    c.y = 0.02f - Vuoto(c);
                    props.Get(anta).AddBox(c, new Vector3(largo, alto, 0.07f), yaw);
                    props.Get(mats.PietraLeccese).AddBox(c + Vector3.up * alto, new Vector3(largo + 0.24f, 0.13f, 0.11f), yaw);
                    porte.Add(new Vector2(c.x, c.z));
                }

                if (finestra >= 0 && lati[finestra].len >= 2.2f && rng.NextDouble() < 0.5)
                {
                    var f = lati[finestra];
                    float yf = Mathf.Atan2(f.fuori.x, f.fuori.z) * Mathf.Rad2Deg;
                    Vector3 m = (f.a + f.b) * 0.5f;
                    m.y = 1.35f - Vuoto(m);
                    props.Get(mats.Get("capanno_vetro", new Color(0.17f, 0.20f, 0.22f), 0.4f)).AddBox(m, new Vector3(0.7f, 0.55f, 0.05f), yf);
                    props.Get(mats.PietraLeccese).AddBox(m - Vector3.up * 0.09f, new Vector3(0.9f, 0.09f, 0.14f), yf);
                }
            }
            if (tipo == "ruins") return;                      // rudere: senza tetto

            // il tetto a falde solo sulle piante semplici e staccate; attaccato a una casa è il solito lastrico
            double tetto = rng.NextDouble();
            bool falde = serra || n <= 5 && vicini.Count == 0 && area >= 9f && tetto < (historic ? 0.35 : 0.55);
            if (falde)
            {
                var copertura = serra ? muro : tetto < 0.18 ? mats.Coppi : mats.Lamiera(rng.Next(4));
                TettoAFalde(buildings.Get(copertura), pianta, height, 0.32f, 1.3f);
                return;
            }
            var mbTetto = buildings.Get(tetto < 0.75 ? mats.Lastrico : tetto < 0.9 ? mats.Guaina : mats.Calce);
            int inizio = mbTetto.vertices.Count;
            foreach (var p in poly)
            {
                mbTetto.vertices.Add(new Vector3(p.x, height, p.y));
                mbTetto.normals.Add(Vector3.up);
                mbTetto.uvs.Add(p * 0.35f);
            }
            foreach (int i in PolygonUtil.Triangulate(poly)) mbTetto.triangles.Add(inizio + i);
            ExtrudeCornice(props.Get(muro), pianta, height - 0.05f, 0.2f, 0.06f, comuni);      // il cordolo che tiene l'acqua
        }
    }
}
