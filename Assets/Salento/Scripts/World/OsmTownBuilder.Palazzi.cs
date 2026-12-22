using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Condomini anni '60-'80: una facciata sola per palazzo (non una fila di casette), colonne di balconi uguali a ogni
    /// piano, scala col vetrocemento sopra il portone, botteghe o garage al piano terra, attico e torrino sul tetto.
    /// Chi è un condominio lo dicono altezza e Resources/Salento/palazzi.json; disegni e pezzi: Tools/modelli/palazzi.py.
    /// </summary>
    public static partial class OsmTownBuilder
    {
        const float Campata = 3.6f, PianoAlto = 3.05f, TerraAlto = 4.1f, Balcone = 1.25f;   // come in palazzi.py

        [Serializable] class CentroJson { public string paese; public float soglia; public List<float> contorno; }
        [Serializable] class StileJson { public string tipo; public List<float> tinte; public int peso; }
        [Serializable]
        class PalazziJson
        {
            public float soglia = 12.5f, sogliaCentro = 17f;
            public List<string> mai = new List<string>(), uffici = new List<string>();
            public List<CentroJson> centri = new List<CentroJson>();
            public List<StileJson> stili = new List<StileJson>();
            public List<float> parapetti, ringhiere, pannelli, tende, terra;
        }

        static PalazziJson s_palazzi;
        static PalazziJson Palazzi
        {
            get
            {
                if (s_palazzi != null) return s_palazzi;
                var ta = Resources.Load<TextAsset>("Salento/palazzi");
                return s_palazzi = ta != null ? JsonUtility.FromJson<PalazziJson>(ta.text) : new PalazziJson();
            }
        }

        static CentroJson CentroDi(string paese)
        {
            foreach (var c in Palazzi.centri) if (c.paese == paese && c.contorno != null && c.contorno.Count >= 6) return c;
            return null;
        }

        /// <summary>Le case qui sono dell'Ottocento? Di solito fino al 60% del raggio del paese; dove il centro vero ha
        /// un'altra forma (Lecce) decide il contorno in palazzi.json. p = metri dal centro.</summary>
        static bool Storico(string paese, Vector2 p, float distNorm)
        {
            var c = CentroDi(paese);
            if (c == null) return distNorm < 0.60f;
            var poly = new List<Vector2>();
            for (int i = 0; i + 1 < c.contorno.Count; i += 2) poly.Add(new Vector2(c.contorno[i], c.contorno[i + 1]));
            return PolygonUtil.Contains(poly, p);
        }

        /// <summary>0 = casa normale, 1 = condominio, 2 = palazzo di uffici, scuola o clinica (niente balconi).</summary>
        static int Condominio(OsmBuilding b, string paese, float h, bool storico)
        {
            var j = Palazzi;
            if (j.stili.Count == 0 || !string.IsNullOrEmpty(b.vernice)) return 0;   // dipinta = casa che si riconosce
            var c = CentroDi(paese);
            if (h < (storico ? c != null ? c.soglia : j.sogliaCentro : j.soglia)) return 0;
            if (b.kind == "castle" || b.kind == "tower" || b.kind == "bell_tower" || b.kind == "train_station" || b.kind == "shed") return 0;
            if (!string.IsNullOrEmpty(b.name))
            {
                foreach (var w in j.uffici) if (b.name.Contains(w)) return 2;
                foreach (var w in j.mai) if (b.name.StartsWith(w) && b.kind != "hotel") return 0;
            }
            return b.kind == "school" || b.kind == "hospital" || b.kind == "public" || b.kind == "government" || b.kind == "university" ? 2 : 1;
        }

        static Color Scelta(List<float> l, System.Random r)
        {
            if (l == null || l.Count < 3) return Color.white;
            int i = r.Next(l.Count / 3) * 3;
            return new Color(l[i], l[i + 1], l[i + 2]);
        }

        /// <summary>L'aspetto di un palazzo: muro, balconi, colori e abitudini di chi ci abita.</summary>
        class Aspetto
        {
            public Material muro, terra;
            public int forma, dietro;                      // forma dei balconi davanti e sul retro (palazzo_balcone_1..5)
            public Color parapetto, ringhiera, pannelli, tela;
            public bool nastro, vetroScala, lesene, finestroni, negozi, sbalzo;
            public double tende, verande;
            public int telo;                               // che tenda: tutte uguali, come vuole il regolamento
            readonly SalentoMaterials m_mats;
            readonly Dictionary<Material, Material> m_tinti = new Dictionary<Material, Material>();

            public Aspetto(SalentoMaterials mats, System.Random r, bool uffici)
            {
                m_mats = mats;
                var j = Palazzi;
                int tot = 0;
                foreach (var s in j.stili) tot += s.peso;
                int q = r.Next(tot);
                var st = j.stili[0];
                foreach (var s in j.stili) { if (q < s.peso) { st = s; break; } q -= s.peso; }
                muro = mats.Palazzo(st.tipo, Scelta(st.tinte, r), 0.35f);
                terra = mats.Palazzo("terra", Scelta(j.terra, r), 0.6f);
                forma = 1 + r.Next(5);
                if (forma == 5 && r.Next(2) == 0) forma = 1;            // le fioriere non sono da tutti
                dietro = r.Next(3) == 0 ? forma : 2;
                parapetto = Scelta(j.parapetti, r); ringhiera = Scelta(j.ringhiere, r); pannelli = Scelta(j.pannelli, r); tela = Scelta(j.tende, r);
                nastro = r.NextDouble() < 0.3;
                vetroScala = r.NextDouble() < 0.55;
                lesene = r.NextDouble() < (uffici ? 0.7 : 0.18);
                finestroni = uffici || r.NextDouble() < 0.25;
                negozi = r.NextDouble() < 0.55;
                sbalzo = r.NextDouble() < 0.6;
                double t = r.NextDouble();
                tende = t < 0.3 ? 0.0 : t < 0.7 ? 0.2 : 0.5;
                verande = r.NextDouble() < 0.4 ? 0.12 : 0.02;
                telo = 1 + r.Next(4);
            }

            /// <summary>Il materiale di un pezzo coi colori di questo palazzo.</summary>
            public Material Tinta(Material m)
            {
                if (m_tinti.TryGetValue(m, out var t)) return t;
                Color c;
                switch (m.name)
                {
                    case "prop_palazzo_muro": c = parapetto; break;
                    case "prop_palazzo_ringhiera": c = ringhiera; break;
                    case "prop_palazzo_pannelli": c = pannelli; break;
                    case "prop_palazzo_tela": c = tela; break;
                    default: return m_tinti[m] = m;
                }
                return m_tinti[m] = m_mats.Get(m.name + "_" + ColorUtility.ToHtmlStringRGB(c), c, 0.1f, m.mainTexture as Texture2D,
                    cutout: m.name == "prop_palazzo_ringhiera");
            }
        }

        // riquadri del disegno (palazzo_<tipo>.png), con quanto spesso si vedono, per tipo di colonna
        static readonly Dictionary<char, int[]> s_riquadri = new Dictionary<char, int[]>
        {
            { 'B', new[] { 4, 4, 4, 5, 5, 6, 14, 14 } }, { 'V', new[] { 7, 7, 8 } }, { 'P', new[] { 12 } }, { 'F', new[] { 1, 1, 1, 2, 2, 3 } },
            { 'G', new[] { 13 } }, { 'W', new[] { 9 } }, { 'D', new[] { 11 } }, { 'M', new[] { 0 } }, { 'S', new[] { 10 } }, { 'T', new[] { 15 } },
        };
        static readonly string[] s_ali = { "BBF", "BFB", "VBF", "BWF", "FBB", "BVB", "BB", "FB", "BF", "VF", "BBWF", "VBB", "FBF", "PPB", "BFFB" };

        /// <summary>Un riquadro di muro: 'cella' del disegno 4 x 4 fra a e b, dalla quota y0 a y1.</summary>
        static void Riquadro(MeshBuilder mb, Vector3 a, Vector3 b, float y0, float y1, int cella, int nu, int nv, float da = 0f, float fino = 1f)
        {
            const float M = 0.6f / 1024f;
            float u = nu + cella % 4 * 0.25f, v = nv + (3 - cella / 4) * 0.25f;
            mb.QuadUV(a + Vector3.up * y0, a + Vector3.up * y1, b + Vector3.up * y1, b + Vector3.up * y0,
                u + M, u + 0.25f - M, v + Mathf.Lerp(M, 0.25f - M, da), v + Mathf.Lerp(M, 0.25f - M, fino));
        }

        /// <summary>Sagome di tutte le case del paese col loro riquadro: per sapere se davanti a una finestra c'è un muro.</summary>
        static List<(Vector2 min, Vector2 max, List<Vector2> poly)> Sagome(OsmTownData data, Vector3 center, Vector2 shift)
        {
            var l = new List<(Vector2, Vector2, List<Vector2>)>(data.buildings.Count);
            foreach (var b in data.buildings)
            {
                var q = ToPoints(b.points, center, shift).ConvertAll(p => new Vector2(p.x, p.z));
                if (q.Count < 3) continue;
                Riquadro(q, out var mn, out var mx, out _);
                l.Add((mn, mx, q));
            }
            return l;
        }

        static void BuildCondominio(SalentoWorld world, MeshBatcher buildings, MeshBatcher props, SalentoMaterials mats, List<Vector3> footprint,
            float height, bool uffici, List<Vector2> porte, bool[] comuni, List<(Vector2 min, Vector2 max, List<Vector2> poly)> sagome, Carreggiate strade)
        {
            var poly = new List<Vector2>(footprint.Count);
            foreach (var p in footprint) poly.Add(new Vector2(p.x, p.z));
            if (poly.Count > 3 && (poly[0] - poly[poly.Count - 1]).sqrMagnitude < 0.01f)
            {
                poly.RemoveAt(poly.Count - 1);
                footprint = footprint.GetRange(0, footprint.Count - 1);
            }
            if (footprint.Count < 3) return;
            bool ccw = PolygonUtil.SignedArea(poly) > 0;
            Riquadro(poly, out var pmin, out var pmax, out var centro);
            var rng = Caso(new Vector3(centro.x, 0f, centro.y));
            var lib = Lib(mats);
            var su = Vector3.up;

            int piani = Mathf.Max(1, Mathf.RoundToInt((height - TerraAlto) / PianoAlto));
            float k = height / (TerraAlto + PianoAlto * piani), terra = TerraAlto * k, piano = PianoAlto * k;

            var vicini = new List<List<Vector2>>();
            foreach (var s in sagome)
                if (s.min.x < pmax.x + 3f && s.max.x > pmin.x - 3f && s.min.y < pmax.y + 3f && s.max.y > pmin.y - 3f
                    && !PolygonUtil.Contains(s.poly, centro)) vicini.Add(s.poly);
            // c'è aria davanti a questo punto della facciata, fino a 'quanto' metri?
            bool Libero(Vector3 p, Vector3 fuori, float quanto)
            {
                for (float d = 0.5f; d <= quanto + 0.01f; d += 0.5f)
                {
                    var q = new Vector2(p.x + fuori.x * d, p.z + fuori.z * d);
                    if (PolygonUtil.Contains(poly, q)) return false;
                    foreach (var v in vicini) if (PolygonUtil.Contains(v, q)) return false;
                }
                return true;
            }

            float quotaCasa = Rilievo.QuotaCasa(footprint);
            bool ancorata = MeshBatcher.Ancorato;
            float Vuoto(Vector3 p) => ancorata ? Mathf.Max(0f, quotaCasa - Rilievo.Quota(p.x, p.z)) : 0f;

            // i lati: quelli che danno sulla strada hanno portone, botteghe e i balconi belli
            int n = footprint.Count, piuLungo = 0;
            var lati = new (Vector3 a, Vector3 b, float len, Vector3 fuori, bool strada)[n];
            bool qualcuno = false;
            for (int i = 0; i < n; i++)
            {
                Vector3 a = footprint[i], b = footprint[(i + 1) % n];
                if (!ccw) { var t = a; a = b; b = t; }
                float len = (b - a).magnitude;
                Vector3 fuori = len > 0.05f ? Vector3.Cross(su, (b - a) / len).normalized : Vector3.forward;
                bool strada = false, muro = comuni != null && comuni[i];
                if (!muro && len >= 6f)
                    for (float d = 2f; d <= 14f && !strada; d += 2f)
                    {
                        Vector3 q = (a + b) * 0.5f + fuori * d;
                        if (strade.Copre(q, -1)) strada = true;
                        else if (vicini.Exists(v => PolygonUtil.Contains(v, new Vector2(q.x, q.z)))) break;
                    }
                lati[i] = (a, b, len, fuori, strada);
                qualcuno |= strada;
                if (!muro && len > lati[piuLungo].len) piuLungo = i;
            }
            if (!qualcuno) lati[piuLungo].strada = true;

            var asp = new Aspetto(mats, rng, uffici);
            var mbCemento = props.Get(mats.Lastrico);
            var mbInsegne = props.Get(mats.InsegnePalazzi);
            var botteghe = new List<int>();                // si pescano senza rimetterle: niente due ferramenta nello stesso palazzo
            int Pesca(bool negozi)
            {
                if (botteghe.Count == 0)
                    botteghe.AddRange(negozi ? new[] { 0, 1, 2, 3, 4, 5, 6, 7, 8 } : new[] { 9, 10, 9, 13, 14, 15, 8, 13, 14 });
                int i = rng.Next(botteghe.Count), c = botteghe[i];
                botteghe.RemoveAt(i);
                return c;
            }
            int insegna = rng.Next(24);
            var attici = new List<List<Vector2>>();
            var torrini = new List<Vector3>();
            float sporge = -1f;

            for (int il = 0; il < n; il++)
            {
                var L = lati[il];
                if (L.len < 0.05f) continue;
                bool comune = comuni != null && comuni[il];
                float yaw = Mathf.Atan2(L.fuori.x, L.fuori.z) * Mathf.Rad2Deg;
                Vector3 dir = (L.b - L.a) / L.len;
                // lati lunghi: più palazzi attaccati, da 20 a 32 m l'uno; agli angoli il palazzo gira con la sua facciata
                int tratti = comune ? 1 : Mathf.Max(1, Mathf.RoundToInt(L.len / 26f));
                for (int t = 0; t < tratti; t++)
                {
                    if (t > 0) { asp = new Aspetto(mats, rng, uffici); botteghe.Clear(); }
                    Vector3 ca = L.a + dir * (L.len * t / tratti), cb = L.a + dir * (L.len * (t + 1) / tratti);
                    float clen = L.len / tratti;
                    int g = Mathf.Max(1, Mathf.RoundToInt(clen / Campata));
                    float w = clen / g;
                    bool cieco = comune || clen < 2.8f;
                    MeshBuilder mb = buildings.Get(asp.muro), mbTerra = buildings.Get(asp.terra);

                    // --- le colonne: stesso disegno a ogni piano, le due ali specchiate attorno alla scala
                    var col = new char[g];
                    bool vivo = !cieco && clen >= 7f && (L.strada || clen >= 13f);
                    int scala = vivo && L.strada && g >= 3 ? g / 2 : -1;
                    string ala = s_ali[rng.Next(s_ali.Length)];
                    for (int c = 0; c < g; c++)
                    {
                        if (cieco) { col[c] = 'M'; continue; }
                        if (c == scala) { col[c] = asp.vetroScala ? 'S' : 'W'; continue; }
                        if (!vivo) { col[c] = "MWFWMTFD"[rng.Next(8)]; continue; }    // fianchi: bagni, qualche finestra, muro
                        int d = scala >= 0 ? Mathf.Abs(c - scala) - 1 : Mathf.Min(c, g - 1 - c);
                        col[c] = ala[d % ala.Length];
                        if (uffici) col[c] = 'G';
                        else if (col[c] == 'F' && asp.finestroni) col[c] = 'G';
                    }

                    // --- dove ci sta un balcone (davanti ci vuole aria)
                    var bal = new bool[g];
                    var aria = new bool[g];
                    for (int c = 0; c < g; c++)
                    {
                        if (cieco) continue;
                        Vector3 m = ca + dir * (w * (c + 0.5f));
                        aria[c] = Libero(m, L.fuori, 2f) && Libero(m - dir * (w * 0.48f), L.fuori, 1.5f) && Libero(m + dir * (w * 0.48f), L.fuori, 1.5f);
                        bool finestraAlta = col[c] == 'B' || col[c] == 'V' || col[c] == 'P';
                        bal[c] = vivo && !uffici && aria[c] && col[c] != 'S' && (finestraAlta || (asp.nastro && col[c] != 'W'));
                        if (finestraAlta && !bal[c]) col[c] = asp.finestroni ? 'G' : 'F';
                    }

                    // --- piano terra: ogni campata scende fino alla sua strada
                    bool davanti = L.strada;
                    for (int c = 0; c < g; c++)
                    {
                        Vector3 a = ca + dir * (w * c), b = ca + dir * (w * (c + 1)), m = (a + b) * 0.5f;
                        float va = Vuoto(a), vb = Vuoto(b), y0 = -Mathf.Min(va, vb);
                        if (y0 > -0.12f) y0 = 0f;
                        int cella = 14;
                        if (!cieco && aria[c])
                        {
                            bool luogo = world.PoiVicino(new Vector2(m.x, m.z), w * 0.5f + 2f);     // qui c'è già una vetrina vera
                            if (c == scala && !luogo)
                            {
                                cella = 11 + rng.Next(2);
                                porte.Add(new Vector2(m.x, m.z));
                                lib.AddInstanced("palazzo_pensilina", m + su * y0, yaw, new Vector3(w / Campata, k, 1f), MeshBatcher.DistanzaDettagli, true, asp.Tinta);
                            }
                            else if (!luogo) cella = Pesca(davanti && asp.negozi && !uffici);
                            if (cella < 6)
                                Insegna(mbInsegne, m + su * (y0 + 3.23f * k), dir, L.fuori, w * 0.86f, 0.52f * k, insegna++ % 24);
                        }
                        float cima = y0 + terra;
                        Riquadro(mbTerra, a, b, y0, cima, cella, rng.Next(40), rng.Next(40));
                        if (y0 < 0f || va > 0.02f || vb > 0.02f)                // zoccolo di marmo giù fino al marciapiede
                        {
                            const float M = 0.6f / 1024f;
                            mbTerra.QuadUV(a, a + su * y0, b + su * y0, b, 0.5f + M, 0.75f - M, M, 0.015f);
                        }
                        float resto = terra - cima;                            // a valle: uno o più piani sotto quello di casa
                        int sotto = resto >= 2.4f ? Mathf.Max(1, Mathf.RoundToInt(resto / piano)) : 0;
                        for (int f = 0; f < sotto; f++)
                            Riquadro(mb, a, b, cima + resto * f / sotto, cima + resto * (f + 1) / sotto, cieco ? 0 : Cella(col[c], rng), rng.Next(40), rng.Next(40));
                        if (sotto == 0 && resto > 0.02f) Riquadro(mb, a, b, cima, terra, 0, 0, 0, 0f, resto / piano);
                    }

                    // --- piani
                    int alloggio = 2 + rng.Next(2);                    // campate per appartamento
                    var scalaP = new Vector3(w / Campata, k, 1f);
                    int forma = davanti ? asp.forma : asp.dietro;
                    for (int f = 0; f < piani; f++)
                    {
                        float y = terra + piano * f;
                        for (int c = 0; c < g; c++)
                        {
                            Vector3 a = ca + dir * (w * c), b = ca + dir * (w * (c + 1)), m = (a + b) * 0.5f + su * y;
                            Riquadro(mb, a, b, y, y + piano, Cella(col[c], rng), rng.Next(40), rng.Next(40));
                            if (cieco) continue;
                            if (!bal[c])
                            {
                                if (aria[c] && (col[c] == 'F' || col[c] == 'W' || col[c] == 'M') && rng.NextDouble() < 0.16)
                                    lib.AddInstanced("palazzo_clima", m + dir * (w * 0.37f) + su * (0.35f * k), yaw, Vector3.one, KitDistance, false);
                                continue;
                            }
                            lib.AddInstanced("palazzo_balcone_" + forma, m, yaw, scalaP, MeshBatcher.DistanzaDettagli, true, asp.Tinta);
                            bool inizio = c == 0 || !bal[c - 1], fine = c == g - 1 || !bal[c + 1];
                            if (inizio) lib.AddInstanced("palazzo_fianco_" + forma, m - dir * (w * 0.5f - 0.05f), yaw, new Vector3(1f, k, 1f), MeshBatcher.DistanzaDettagli, false, asp.Tinta);
                            if (fine) lib.AddInstanced("palazzo_fianco_" + forma, m + dir * (w * 0.5f - 0.05f), yaw, new Vector3(1f, k, 1f), MeshBatcher.DistanzaDettagli, false, asp.Tinta);
                            else if ((c + 1) % alloggio == 0)               // qui finisce un appartamento
                                lib.AddInstanced("palazzo_divisorio", m + dir * (w * 0.5f), yaw, new Vector3(1f, k, 1f), KitDistance, false);
                            // quello che ci mette la gente
                            if (forma != 2 && forma != 5 && rng.NextDouble() < asp.verande)
                                lib.AddInstanced("palazzo_veranda", m, yaw, scalaP, MeshBatcher.DistanzaDettagli, false);
                            else if (rng.NextDouble() < asp.tende)
                                lib.AddInstanced("palazzo_tenda_" + (rng.Next(5) == 0 ? 3 : asp.telo), m, yaw, scalaP, MeshBatcher.DistanzaDettagli, false, asp.Tinta);
                            if (forma != 5 && rng.NextDouble() < 0.07)
                                lib.AddInstanced("palazzo_panni_" + (1 + rng.Next(2)), m, yaw, scalaP, KitDistance, false);
                            if (forma != 1 && forma != 5 && rng.NextDouble() < 0.16)
                                lib.AddInstanced("palazzo_piante_" + (1 + rng.Next(2)), m, yaw, scalaP, KitDistance, false);
                            if (rng.NextDouble() < 0.12)
                                lib.AddInstanced("palazzo_clima", m + dir * (w * 0.36f) + su * (1.7f * k), yaw, Vector3.one, KitDistance, false);
                            if (rng.NextDouble() < 0.05)
                                lib.AddInstanced("palazzo_parabola", m + dir * (w * (rng.Next(2) == 0 ? 0.35f : -0.35f)) + su * (0.92f * k) + L.fuori * (Balcone - 0.1f), yaw, Vector3.one, KitDistance, false);
                        }
                    }
                    // lesene di cemento fra una campata e l'altra, da terra al tetto
                    if (asp.lesene && vivo)
                        for (int c = 0; c <= g; c++)
                            if (c == 0 || c == g || (!(bal[c - 1] || bal[c]) && aria[c - 1] && aria[c]))
                                if (Libero(ca + dir * Mathf.Clamp(w * c, 0.3f, clen - 0.3f), L.fuori, 0.5f))
                                    mbCemento.AddBox(ca + dir * Mathf.Clamp(w * c, 0.14f, clen - 0.14f) + L.fuori * 0.07f + su * terra, new Vector3(0.28f, height - terra, 0.14f), yaw);

                    // --- tetto: parapetto, copertina, attico arretrato
                    float par = 0.95f;
                    Vector3 dentro = -L.fuori;
                    Riquadro(mb, ca, cb, height, height + par, 0, 0, 0, 0f, par / piano);
                    Riquadro(mb, cb + dentro * 0.16f, ca + dentro * 0.16f, height, height + par, 0, 0, 0, 0.1f, 0.1f + par / piano);
                    mbCemento.AddBox((ca + cb) * 0.5f + dentro * 0.08f + su * (height + par), new Vector3(clen, 0.06f, 0.26f), yaw);
                    if (asp.sbalzo && sporge < 0f) sporge = 0.3f;
                    if (scala >= 0)
                    {
                        Vector3 q = ca + dir * (w * (scala + 0.5f)) + dentro * 5f;
                        if (PolygonUtil.Contains(poly, new Vector2(q.x, q.z)) && !torrini.Exists(o => (o - q).sqrMagnitude < 220f))
                        {
                            torrini.Add(q);
                            lib.AddInstanced("palazzo_torrino", q + su * height, yaw + 180f, Vector3.one, 700f, true, asp.Tinta);
                            Vector3 qa = q + dir * 3f + dentro * 1f;
                            if (PolygonUtil.Contains(poly, new Vector2(qa.x, qa.z)))
                                lib.AddInstanced("palazzo_antenne", qa + su * height, (float)rng.NextDouble() * 180f, Vector3.one, KitDistance, false);
                        }
                    }
                    if (vivo && !uffici && piani >= 3 && g >= 4 && rng.NextDouble() < 0.35)
                    {
                        // attico: arretrato di 2,6 m, largo metà palazzo, da una parte della scala
                        int c0 = rng.Next(2) == 0 ? 0 : g / 2 + 1, c1 = c0 == 0 ? g / 2 : g;
                        Vector3 a = ca + dir * (w * c0 + 0.6f) + dentro * 2.6f, b = ca + dir * (w * c1 - 0.6f) + dentro * 2.6f, fa = a + dentro * 6f, fb = b + dentro * 6f;
                        var pianta = new List<Vector2> { new Vector2(a.x, a.z), new Vector2(b.x, b.z), new Vector2(fb.x, fb.z), new Vector2(fa.x, fa.z) };
                        bool ok = c1 - c0 >= 2 && !attici.Exists(o => SiCoprono(o, pianta)) && !torrini.Exists(o => PolygonUtil.Contains(pianta, new Vector2(o.x, o.z)));
                        foreach (var q in pianta) ok = ok && PolygonUtil.Contains(poly, q);
                        ok = ok && PolygonUtil.Contains(poly, (pianta[0] + pianta[2]) * 0.5f) && PolygonUtil.Contains(poly, (pianta[2] + pianta[3]) * 0.5f);
                        if (ok)
                        {
                            attici.Add(pianta);
                            float y1 = height + 2.75f;
                            int na = Mathf.Max(1, Mathf.RoundToInt((b - a).magnitude / Campata));
                            for (int c = 0; c < na; c++)
                                Riquadro(mb, Vector3.Lerp(a, b, (float)c / na), Vector3.Lerp(a, b, (c + 1f) / na), height, y1, Cella("BVBF"[rng.Next(4)], rng), rng.Next(40), rng.Next(40), 0f, 0.9f);
                            Riquadro(mb, b, Vector3.Lerp(b, fb, 0.6f), height, y1, 9, rng.Next(40), rng.Next(40), 0f, 0.9f);
                            Riquadro(mb, Vector3.Lerp(b, fb, 0.6f), fb, height, y1, 0, 0, 0, 0f, 0.9f);
                            Riquadro(mb, fb, fa, height, y1, 0, 0, 0, 0f, 0.9f);
                            Riquadro(mb, fa, a, height, y1, 0, 0, 0, 0f, 0.9f);
                            mbCemento.AddBox((a + b) * 0.5f + dentro * 2.7f + su * y1, new Vector3((b - a).magnitude + 0.7f, 0.2f, 7.4f), yaw, true);
                        }
                    }
                }
            }

            // --- solaio di copertura e quello che ci sta sopra
            var mbTetto = buildings.Get(rng.NextDouble() < 0.6 ? mats.Guaina : mats.Lastrico);
            int start = mbTetto.vertices.Count;
            foreach (var p in poly)
            {
                mbTetto.vertices.Add(new Vector3(p.x, height, p.y));
                mbTetto.normals.Add(su);
                mbTetto.uvs.Add(p * 0.35f);
            }
            foreach (int idx in PolygonUtil.Triangulate(poly)) mbTetto.triangles.Add(start + idx);
            if (sporge > 0f) ExtrudeCornice(mbCemento, footprint, height - 0.16f, 0.2f, sporge, comuni);

            float area = Mathf.Abs(PolygonUtil.SignedArea(poly));
            var mbFerro = props.Get(mats.Ferro);
            var mbBianco = props.Get(mats.Faro);
            for (int giro = Mathf.Clamp(Mathf.RoundToInt(area / 45f), 1, 24); giro > 0; giro--)
            {
                var q = new Vector2(Mathf.Lerp(pmin.x, pmax.x, (float)rng.NextDouble()), Mathf.Lerp(pmin.y, pmax.y, (float)rng.NextDouble()));
                if (!PolygonUtil.Contains(poly, q) || (PolygonUtil.ClosestPointOnPolygonEdge(poly, q, out _) - q).sqrMagnitude < 1.7f * 1.7f) continue;
                if (attici.Exists(o => PolygonUtil.Contains(o, q)) || torrini.Exists(o => (new Vector2(o.x, o.z) - q).sqrMagnitude < 12f)) continue;
                Vector3 p = new Vector3(q.x, height, q.y);
                int che = rng.Next(5);
                if (che <= 1)                                              // le cisterne: in coppia, come sui tetti veri
                {
                    mbFerro.AddBox(p, new Vector3(2.4f, 0.3f, 1f), 0f);
                    for (int s = -1; s <= 1; s += 2) mbBianco.AddCylinder(p + new Vector3(s * 0.6f, 0.3f, 0f), 0.52f, 1.15f, 10);
                }
                else if (che == 2) lib.AddInstanced("palazzo_antenne", p, (float)rng.NextDouble() * 180f, Vector3.one * 0.8f, KitDistance, false);
                else if (che == 3) lib.AddInstanced("palazzo_parabola", p, 160f, Vector3.one * 1.3f, KitDistance, false);
                else                                                       // solare termico
                {
                    props.Get(mats.Get("pannello_solare", new Color(0.12f, 0.16f, 0.26f), 0.7f)).AddBox(p + su * 0.3f, new Vector3(2f, 0.06f, 1.1f), 0f);
                    mbFerro.AddBox(p, new Vector3(1.9f, 0.3f, 0.06f), 0f);
                    mbBianco.AddBox(p + new Vector3(0f, 0.8f, 0.55f), new Vector3(1.8f, 0.45f, 0.45f), 0f);
                }
            }
        }

        /// <summary>I numeri a caso di una casa, legati al suo posto: se cambia una casa, le altre del paese restano com'erano
        /// (con una sequenza sola per tutto il paese bastava toglierne una e cambiavano porte e colori a tutte).</summary>
        static System.Random Caso(Vector3 p) => new System.Random(Mathf.RoundToInt(p.x * 7f) * 73856093 ^ Mathf.RoundToInt(p.z * 7f) * 19349663);

        static int Cella(char colonna, System.Random rng)
        {
            var l = s_riquadri[colonna];
            return l[rng.Next(l.Length)];
        }

        /// <summary>Insegna di bottega: cassonetto sottile sopra la vetrina, riga del disegno palazzo_insegne.png (2 x 12).</summary>
        static void Insegna(MeshBuilder mb, Vector3 centro, Vector3 dir, Vector3 fuori, float larga, float alta, int quale)
        {
            float u0 = quale % 2 * 0.5f + 0.002f, u1 = u0 + 0.496f, v1 = 1f - quale / 2 * (42f / 512f) - 0.002f, v0 = v1 - 42f / 512f + 0.004f;
            Vector3 x = dir * (larga * 0.5f), y = Vector3.up * (alta * 0.5f), z = fuori * 0.14f;
            Vector3 a = centro - x - y, b = centro - x + y, c = centro + x + y, d = centro + x - y;
            mb.QuadUV(a + z, b + z, c + z, d + z, u0, u1, v0, v1);
            mb.QuadUV(a, b, b + z, a + z, u0, u0 + 0.004f, v0, v1);
            mb.QuadUV(d + z, c + z, c, d, u0, u0 + 0.004f, v0, v1);
            mb.QuadUV(b + z, b, c, c + z, u0, u1, v0, v0 + 0.004f);
            mb.QuadUV(a, a + z, d + z, d, u0, u1, v0, v0 + 0.004f);
        }
    }
}
