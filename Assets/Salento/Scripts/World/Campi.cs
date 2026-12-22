using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Che cosa c'è nei campi: muretti a secco sui confini, vigne, orti, serre, pannelli solari, balle di fieno, papaveri,
    /// fichi d'India, casolari, pozzi, menhir, dolmen e specchie, pali della luce lungo le strade. Esiste solo attorno
    /// alla camera: un campo da 160 m per volta (la griglia di CountrysideGenerator.Campo), creato e buttato mentre ci
    /// si sposta e sempre uguale, perché il caso dipende dal campo. I pezzi grandi si creano da lontano, quelli piccoli a
    /// ridosso; i collider (una mesh di scatole per campo) solo attorno al giocatore. I modelli sono in
    /// Resources/Salento/Props, fatti da Tools/modelli/campagna_arredi.py.
    /// </summary>
    public class Campi : MonoBehaviour
    {
        const float Campo = CountrysideGenerator.Campo;
        const int RaggioGrandi = 4, RaggioPiccoli = 2;   // campi attorno a quello della camera: 640 e 320 m
        const float DistanzaUrto = 60f;                  // dal bordo del campo

        /// <summary>Che cosa si coltiva in un seminativo; fino a Solare il campo è pieno e non ha alberi in mezzo.</summary>
        public enum Uso { Vigna, Orto, Serre, Solare, Fieno, Fiorito, Arato, Uliveto }

        // ---- che cosa c'è in un campo (lo sa anche CountrysideGenerator, per non piantarci sopra gli alberi)

        public static Uso UsoDi(int cx, int cz)
        {
            if (!CountrysideGenerator.Seminativo(cx, cz)) return Uso.Uliveto;
            float s = CountrysideGenerator.Sorte(cx, cz, 4);
            // oltre 0,62 lo shader del terreno lo dipinge verde (grano, foraggio)
            if (CountrysideGenerator.Sorte(cx, cz, 2) > 0.62f) return s < 0.45f ? Uso.Fieno : Uso.Fiorito;
            return s < 0.5f ? Uso.Vigna : s < 0.68f ? Uso.Orto : s < 0.75f ? Uso.Serre : s < 0.81f ? Uso.Solare : Uso.Arato;
        }

        // nome, quanto spesso, raggio libero attorno
        static readonly (string nome, float quota, float raggio)[] s_neiCampi =
        {
            ("casolare_1", 0.07f, 9f), ("casolare_3", 0.06f, 11f), ("casolare_2", 0.05f, 8f), ("pozzo", 0.06f, 4f), ("vasca_irrigua", 0.05f, 6f),
            ("catasta_legna", 0.05f, 2.5f), ("traino", 0.04f, 4f), ("cassette_olive", 0.04f, 2f), ("specchia", 0.035f, 7f), ("menhir", 0.015f, 3f), ("dolmen", 0.01f, 4f),
        };
        static readonly (string nome, float quota, float raggio)[] s_nelleMacchie =
        {
            ("casolare_2", 0.09f, 8f), ("specchia", 0.1f, 7f), ("pozzo", 0.04f, 4f), ("dolmen", 0.02f, 4f), ("menhir", 0.02f, 3f),
        };

        /// <summary>Il pezzo grosso del campo, se c'è: un casolare, un pozzo, un menhir...</summary>
        public static bool Punto(SalentoWorld world, int cx, int cz, out Vector3 p, out float raggio, out string nome, out float giro)
        {
            nome = null; raggio = 0f; giro = 0f;
            p = new Vector3((cx + 0.22f + 0.56f * CountrysideGenerator.Sorte(cx, cz, 6)) * Campo, 0f, (cz + 0.22f + 0.56f * CountrysideGenerator.Sorte(cx, cz, 7)) * Campo);
            int classe = Suolo.Classe(p.x, p.z);
            var scelta = classe == Suolo.Coltura || classe == Suolo.Terra ? s_neiCampi : classe == Suolo.Incolto || classe == Suolo.Macchia ? s_nelleMacchie : null;
            if (scelta == null) return false;
            float s = CountrysideGenerator.Sorte(cx, cz, 5);
            foreach (var v in scelta)
            {
                if ((s -= v.quota) >= 0f) continue;
                nome = v.nome; raggio = v.raggio;
                break;
            }
            if (nome == null) return false;
            Uso uso = UsoDi(cx, cz);
            if (uso == Uso.Serre || uso == Uso.Solare) return false;
            giro = CountrysideGenerator.Sorte(cx, cz, 3) * 90f + 90f * Mathf.Floor(CountrysideGenerator.Sorte(cx, cz, 8) * 4f);
            var p2 = new Vector2(p.x, p.z);
            if (!world.IsOnLand(p) || world.IsInsideAnyTown(p2, 30f + raggio) || world.IsInsidePoiClearance(p2, 12f + raggio) || world.PoiVicino(p2, 20f)) return false;
            if (world.DistanceToNearestRoad(p2, out _) < raggio + 10f) return false;         // a 9 m dalla strada ci sono i cartelloni
            for (int i = 0; i < 4; i++)
            {
                var a = new Vector3(p.x + (i % 2 * 2 - 1) * (raggio + 2f), 0f, p.z + (i / 2 * 2 - 1) * (raggio + 2f));
                if (!world.IsOnLand(a) || world.IsInsidePoiClearance(new Vector2(a.x, a.z), 0f)) return false;
            }
            // in pendenza un muro resterebbe per aria: le fondamenta arrivano a un metro e mezzo
            float lo = float.MaxValue, hi = float.MinValue;
            for (int i = 0; i < 9; i++)
            {
                float q = Rilievo.Quota(p.x + (i % 3 - 1) * raggio * 0.8f, p.z + (i / 3 - 1) * raggio * 0.8f);
                lo = Mathf.Min(lo, q); hi = Mathf.Max(hi, q);
            }
            return hi - lo < (raggio > 5f ? 1.2f : 0.5f);
        }

        // ---- il percorso dei confini: lo stesso rumore dello shader Salento/Terreno

        /// <summary>I punti della texture di rumore del terreno (128 x 128), messi da SalentoMaterials.</summary>
        public static Color32[] Rumore;

        static Vector3 Rumori(float x, float z, float scala)
        {
            if (Rumore == null) return Vector3.one * 0.5f;
            float u = x * scala * 128f - 0.5f, v = z * scala * 128f - 0.5f;
            int x0 = Mathf.FloorToInt(u), y0 = Mathf.FloorToInt(v);
            float fx = u - x0, fy = v - y0;
            Vector3 P(int a, int b) { var c = Rumore[(b & 127) * 128 + (a & 127)]; return new Vector3(c.r, c.g, c.b) / 255f; }
            return Vector3.Lerp(Vector3.Lerp(P(x0, y0), P(x0 + 1, y0), fx), Vector3.Lerp(P(x0, y0 + 1), P(x0 + 1, y0 + 1), fx), fy);
        }

        /// <summary>Punto del confine del campo a t metri dal suo inizio: il lato ovest (lungo z) o quello sud (lungo x).</summary>
        static Vector3 Confine(int cx, int cz, bool ovest, float t)
        {
            float x = cx * Campo + (ovest ? 0f : t), z = cz * Campo + (ovest ? t : 0f);
            Vector3 p = new Vector3(x, 0f, z);
            for (int i = 0; i < 4; i++)       // il rumore dipende dal punto: pochi giri bastano
            {
                Vector3 r = Rumori(p.x, p.z, 0.00039f);
                if (ovest) p.x = x - (r.y - 0.5f) * 10f; else p.z = z - (r.z - 0.5f) * 10f;
            }
            return p;
        }

        // ---- le forme

        class Forma { public string nome; public List<(Mesh mesh, Material mat)> pezzi; public List<float> scatole; public float distanza; public bool ombre; public readonly List<Matrix4x4> vicine = new List<Matrix4x4>(), lontane = new List<Matrix4x4>(); }
        readonly List<Forma> m_forme = new List<Forma>();
        readonly Dictionary<string, int> m_indice = new Dictionary<string, int>();

        class Cella
        {
            public Bounds bounds;
            public readonly Dictionary<int, List<Matrix4x4>> cose = new Dictionary<int, List<Matrix4x4>>();
            public bool piccoli;          // già fatti
            public GameObject solido;     // collider, null = non ancora
        }
        readonly Dictionary<Vector2Int, Cella> m_celle = new Dictionary<Vector2Int, Cella>();
        readonly Dictionary<Vector2Int, List<(Vector3 p, float giro, Vector3 dopo)>> m_pali = new Dictionary<Vector2Int, List<(Vector3, float, Vector3)>>();
        readonly List<Vector2Int> m_via = new List<Vector2Int>();
        readonly Plane[] m_piani = new Plane[6];
        SalentoWorld m_world;
        Cella m_qui;

        void Aggiungi(PropLibrary lib, string nome, float distanza, bool ombre, Material[] tinte = null)
        {
            var pezzi = lib.Pezzi(nome);
            if (pezzi == null) return;
            m_indice[nome] = m_forme.Count;
            for (int k = 0; k < (tinte?.Length ?? 1); k++)
            {
                var questi = tinte == null ? pezzi : pezzi.ConvertAll(p => (p.mesh, tinte[k]));
                foreach (var (_, mat) in questi) mat.enableInstancing = true;
                m_forme.Add(new Forma { nome = nome, pezzi = questi, scatole = lib.Scatole(nome), distanza = distanza, ombre = ombre });
            }
        }

        public void Init(SalentoWorld world, SalentoMaterials m, PropLibrary lib)
        {
            m_world = world;
            var pietre = m.MurettiDeiCampi;
            foreach (var n in new[] { "muretto_campo_1", "muretto_campo_2", "muretto_campo_rotto" }) Aggiungi(lib, n, 300f, true, pietre);
            foreach (var (n, _, _) in s_neiCampi) Aggiungi(lib, n, n.StartsWith("casolare") || n == "specchia" ? 640f : 350f, true);
            foreach (var n in new[] { "serra", "pannelli_solari", "palo_luce" }) Aggiungi(lib, n, 560f, true);
            Aggiungi(lib, "filo_luce", 260f, false);
            foreach (var n in new[] { "fico_india_1", "fico_india_2", "fico_india_3", "balla_fieno", "balle_pila" }) Aggiungi(lib, n, 260f, true);
            foreach (var n in new[] { "vigna_alberello", "vigna_filare", "orto_pomodori", "orto_carciofi" }) Aggiungi(lib, n, 230f, false);
            foreach (var n in new[] { "agave_1", "spaventapasseri" }) Aggiungi(lib, n, 180f, true);
            foreach (var n in new[] { "erba_fiorita", "erba_secca" }) Aggiungi(lib, n, 130f, false);
            Pali();
        }

        /// <summary>Pali della luce lungo provinciali e statali, uno ogni 45 m sullo stesso lato, col filo fino al palo dopo.</summary>
        void Pali()
        {
            foreach (var (road, linea) in m_world.Roads2D)
            {
                if (road.kind == "ferrovia" || road.kind == "superstrada" || road.kind == "rampa" || road.kind == "sterrata") continue;
                int lato = SalentoWorld.Hash(road.id) % 2 == 0 ? 1 : -1;
                float prossimo = 20f;
                Vector3? prima = null;
                Vector2Int cellaPrima = default;
                int quale = 0;
                for (int i = 0; i + 1 < linea.Count; i++)
                {
                    Vector2 a = linea[i], b = linea[i + 1];
                    float len = (b - a).magnitude;
                    if (len < 0.01f) continue;
                    Vector2 d = (b - a) / len;
                    for (; prossimo <= len; prossimo += 45f)
                    {
                        Vector2 p2 = a + d * prossimo + new Vector2(d.y, -d.x) * (lato * (road.width * 0.5f + 4.2f));
                        var p = new Vector3(p2.x, 0f, p2.y);
                        bool ok = m_world.IsOnLand(p) && !m_world.IsInsideAnyTown(p2, 5f) && !m_world.IsInsidePoiClearance(p2, 3f) && m_world.DistanceToNearestRoad(p2, out _) > 3.5f;
                        if (!ok) { prima = null; continue; }
                        p = Rilievo.Su(p);
                        var k = CellaDi(p);
                        if (!m_pali.TryGetValue(k, out var l)) m_pali[k] = l = new List<(Vector3, float, Vector3)>();
                        if (prima.HasValue && (prima.Value - p).magnitude < 60f)
                        {
                            var lp = m_pali[cellaPrima];
                            var v = lp[quale]; v.dopo = p; lp[quale] = v;
                        }
                        l.Add((p, Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg, Vector3.zero));
                        prima = p; cellaPrima = k; quale = l.Count - 1;
                    }
                    prossimo -= len;
                }
            }
        }

        static Vector2Int CellaDi(Vector3 p) => new Vector2Int(Mathf.FloorToInt(p.x / Campo), Mathf.FloorToInt(p.z / Campo));

        // ---- riempimento

        void Metti(string nome, Matrix4x4 m, int tinta = 0)
        {
            if (!m_indice.TryGetValue(nome, out int i)) return;
            i += tinta;
            if (!m_qui.cose.TryGetValue(i, out var l)) m_qui.cose[i] = l = new List<Matrix4x4>();
            l.Add(m);
        }

        void Metti(string nome, Vector3 p, float giro, float scala = 1f)
            => Metti(nome, Matrix4x4.TRS(Rilievo.A(p), Quaternion.Euler(0f, giro, 0f), Vector3.one * scala));

        /// <summary>Un pezzo lungo disteso fra due punti, che segue la pendenza (lungo = metri del modello).</summary>
        void Stendi(string nome, Vector3 a, Vector3 b, float lungo, int tinta = 0)
        {
            a = Rilievo.A(a); b = Rilievo.A(b);
            Vector3 d = b - a;
            Metti(nome, Matrix4x4.TRS((a + b) * 0.5f, Quaternion.LookRotation(d), new Vector3(1f, 1f, d.magnitude / lungo)), tinta);
        }

        static void Permuta(int cx, int cz, int seme, out System.Random rng) => rng = new System.Random(cx * 73856093 ^ cz * 19349663 ^ seme * 83492791);

        bool m_vicinoStrada, m_vicinoPaese, m_vicinoLuogo;

        void Vicinanze(int cx, int cz)
        {
            var c = new Vector2((cx + 0.5f) * Campo, (cz + 0.5f) * Campo);
            m_vicinoStrada = m_world.DistanceToNearestRoad(c, out _) < 130f;
            m_vicinoPaese = m_world.IsInsideAnyTown(c, 150f);
            // le sagome (un parco) possono entrare nel campo solo da un angolo: si guarda a scacchi di 40 m
            m_vicinoLuogo = m_world.IsInsidePoiClearance(c, 130f);
            for (int i = 0; i < 25 && !m_vicinoLuogo; i++)
                m_vicinoLuogo = m_world.IsInsidePoiClearance(c + new Vector2(i % 5 - 2, i / 5 - 2) * 40f, 0f);
        }

        /// <summary>Terra libera, a 'strada' metri dalle carreggiate; fuori da paesi e luoghi.</summary>
        bool Libero(Vector3 p, float strada)
        {
            var p2 = new Vector2(p.x, p.z);
            return m_world.IsOnLand(p) && (!m_vicinoLuogo || FuoriDaiLuoghi(p2)) && !(m_vicinoStrada && m_world.DistanceToNearestRoad(p2, out _) < strada)
                && !(m_vicinoPaese && m_world.IsInsideAnyTown(p2, 30f));
        }

        /// <summary>Lontano 6 m dai luoghi; le sagome (clearArea) non hanno margine: si guarda anche tutto attorno.</summary>
        bool FuoriDaiLuoghi(Vector2 p)
        {
            for (int i = 0; i < 4; i++)
                if (m_world.IsInsidePoiClearance(p + new Vector2(i % 2 * 2 - 1, i / 2 * 2 - 1) * 4f, 2f)) return false;
            return !m_world.IsInsidePoiClearance(p, 6f);
        }

        static float Bordo(int cx, int cz, Vector3 p)
            => Campo * 0.5f - Mathf.Max(Mathf.Abs(p.x - (cx + 0.5f) * Campo), Mathf.Abs(p.z - (cz + 0.5f) * Campo));

        /// <summary>Quello che si vede da lontano: casolari e simili, serre, pannelli, pali.</summary>
        void Grandi(int cx, int cz)
        {
            Vicinanze(cx, cz);
            Permuta(cx, cz, 21, out var rng);
            float R() => (float)rng.NextDouble();
            if (m_pali.TryGetValue(new Vector2Int(cx, cz), out var pali))
                foreach (var (p, giro, dopo) in pali)
                {
                    Metti("palo_luce", Matrix4x4.TRS(p, Quaternion.Euler(0f, giro, 0f), Vector3.one));
                    if (dopo == Vector3.zero) continue;
                    Vector3 d = dopo - p;
                    Metti("filo_luce", Matrix4x4.TRS(p + Vector3.up * 7.9f, Quaternion.LookRotation(d), new Vector3(1f, 0.9f, d.magnitude)));
                }
            if (Punto(m_world, cx, cz, out Vector3 pp, out float raggio, out string nome, out float g))
            {
                Metti(nome, pp, g);
                Quaternion q = Quaternion.Euler(0f, g, 0f);
                if (nome.StartsWith("casolare"))
                {
                    // attorno alla casa: fichi d'India dietro, la legna, le cassette, il traìno; nel rudere ci cresce il fico
                    Metti("fico_india_2", nome == "casolare_2" ? pp + q * new Vector3(1.2f, 0f, 0.6f) : pp + q * new Vector3(-3f, 0f, raggio - 2.5f), R() * 360f, 1.2f);
                    Metti("fico_india_" + (1 + rng.Next(3)), pp + q * new Vector3(2.5f, 0f, raggio - 2f), R() * 360f);   // tutto entro raggio + 2, che Punto ha controllato
                    if (nome != "casolare_2")
                    {
                        if (R() < 0.6f) Metti("catasta_legna", pp + q * new Vector3(-raggio + 1f, 0f, -2.5f), g + 90f);
                        if (R() < 0.5f) Metti("cassette_olive", pp + q * new Vector3(4f, 0f, -raggio + 4f), g + R() * 30f);
                        if (R() < 0.3f) Metti("traino", pp + q * new Vector3(-3.5f, 0f, -raggio - 1f), g + 50f + R() * 80f);
                    }
                }
            }
            if (Suolo.Classe((cx + 0.5f) * Campo, (cz + 0.5f) * Campo) != Suolo.Coltura) return;
            var uso = UsoDi(cx, cz);
            if (uso != Uso.Serre && uso != Uso.Solare) return;
            // file dritte: le serre lungo un lato del campo, i pannelli verso sud
            bool serre = uso == Uso.Serre;
            float px = serre ? 10.5f : 10.2f, pz = serre ? 36f : 6.5f, mx = serre ? 4f : 5f, mz = serre ? 15f : 1.5f;
            for (float x = 24f; x < Campo - 24f; x += px)
                for (float z = serre ? 32f : 24f; z < Campo - (serre ? 32f : 24f); z += pz)
                {
                    if (!serre && Mathf.Abs(x - Campo * 0.5f) < 5.2f) continue;       // la corsia di mezzo
                    var c = new Vector3(cx * Campo + x, 0f, cz * Campo + z);
                    bool ok = true;
                    for (int i = -1; i <= 1 && ok; i++)
                        ok = Suolo.Classe(c.x + mx * i, c.z + mz * i) == Suolo.Coltura && Libero(c + new Vector3(mx * i, 0f, mz * i), 9f)
                            && Libero(c + new Vector3(-mx * i, 0f, mz * i), 9f);
                    if (!ok) continue;
                    if (serre)
                    {
                        // di traverso alla pendenza una serra da 8 m resterebbe storta: solo dov'è quasi piano
                        float q0 = (Rilievo.Quota(c.x, c.z - 15f) + Rilievo.Quota(c.x, c.z + 15f)) * 0.5f;
                        if (Mathf.Abs(Rilievo.Quota(c.x - 4f, c.z) - Rilievo.Quota(c.x + 4f, c.z)) < 0.5f && Mathf.Abs(Rilievo.Quota(c.x, c.z) - q0) < 0.4f) Stendi("serra", c - Vector3.forward * 15f, c + Vector3.forward * 15f, 30f);
                    }
                    else
                    {
                        Vector3 a = Rilievo.A(c - Vector3.right * 5f), b = Rilievo.A(c + Vector3.right * 5f);
                        if (Mathf.Abs(Rilievo.Quota(c.x, c.z - 1.5f) - Rilievo.Quota(c.x, c.z + 1.5f)) > 0.5f || Mathf.Abs(a.y - b.y) > 1.5f) continue;
                        Metti("pannelli_solari", Matrix4x4.TRS((a + b) * 0.5f, Quaternion.Euler(0f, 0f, Mathf.Atan2(b.y - a.y, b.x - a.x) * Mathf.Rad2Deg), Vector3.one));
                    }
                }
        }

        /// <summary>Quello che conta da vicino: muretti, filari, balle, fichi d'India, erba.</summary>
        void Piccoli(int cx, int cz)
        {
            Vicinanze(cx, cz);
            Permuta(cx, cz, 22, out var rng);
            float R() => (float)rng.NextDouble();
            Vector3 o = new Vector3(cx * Campo, 0f, cz * Campo), centro = o + new Vector3(Campo, 0f, Campo) * 0.5f;
            bool punto = Punto(m_world, cx, cz, out Vector3 pp, out float raggio, out _, out _);
            bool Sgombro(Vector3 p, float margine) => !punto || (p - pp).sqrMagnitude > (raggio + margine) * (raggio + margine);

            // --- muretti sui confini ovest e sud: gli altri due sono dei campi accanto
            const int Pezzi = 26;
            for (int lato = 0; lato < 2; lato++)
            {
                Vector3 a = Confine(cx, cz, lato == 0, 0f);
                for (int i = 0; i < Pezzi; i++)
                {
                    Vector3 b = Confine(cx, cz, lato == 0, (i + 1) * Campo / Pezzi), da = a, mid = (a + b) * 0.5f;
                    a = b;
                    float r = R(), r2 = R(), r3 = R(), r4 = R();
                    if (Suolo.Classe(mid.x, mid.z) != Suolo.Coltura || !Libero(da, 4.5f) || !Libero(mid, 4.5f) || !Libero(b, 4.5f)) continue;
                    Vector3 fuori = Vector3.Cross(Vector3.up, (b - da).normalized) * (r4 < 0.5f ? -1f : 1f);
                    bool muro = Rumori(mid.x, mid.z, 0.000078f).x >= 0.3f;
                    if (muro && r >= 0.09f)     // un varco ogni tanto, per passare con l'auto
                        Stendi(r < 0.17f ? "muretto_campo_rotto" : r2 < 0.5f ? "muretto_campo_1" : "muretto_campo_2", da, b, 6f, SalentoMaterials.QualePietra(mid));
                    // lungo il confine: fichi d'India a macchie, erba alta, qualche agave
                    bool macchia = Mathf.PerlinNoise(mid.x * 0.02f + 31f, mid.z * 0.02f + 77f) > 0.58f;
                    if (r >= 0.09f && r3 < (macchia ? 0.6f : 0.03f)) Metti("fico_india_" + (1 + rng.Next(3)), mid + fuori * (1.3f + r4), r2 * 360f, 0.85f + r4 * 0.7f);
                    else if (r3 > 0.975f) Metti("agave_1", mid + fuori * 1.6f, r2 * 360f, 0.8f + r4 * 0.6f);
                    else if (r3 > 0.45f) Metti(r3 > 0.75f ? "erba_fiorita" : "erba_secca", mid + fuori * (0.8f + r4 * 0.8f), r2 * 360f, 0.8f + r4 * 0.6f);
                }
            }

            // --- ciò che si coltiva
            Uso uso = UsoDi(cx, cz);
            Quaternion q = Quaternion.Euler(0f, CountrysideGenerator.Sorte(cx, cz, 3) * 90f, 0f);
            Vector3 lungo = q * Vector3.forward;
            bool Coltivato(Vector3 p, float dalBordo) => Bordo(cx, cz, p) > dalBordo && Suolo.Classe(p.x, p.z) == Suolo.Coltura && Sgombro(p, 3f) && Libero(p, 7f);
            void Filari(string nome, float passo, float mezzo, float manca)
            {
                for (float x = -mezzo; x <= mezzo; x += passo)
                    for (float z = -mezzo; z < mezzo; z += 8f)
                    {
                        if (R() < manca) continue;
                        Vector3 a = centro + q * new Vector3(x, 0f, z), b = a + lungo * 8f;
                        if (Coltivato(a, 13f) && Coltivato(b, 13f)) Stendi(nome, a, b, 8f);
                    }
            }
            void Sparsi(string nome, int quanti, float dalBordo, float scala)
            {
                for (int i = 0; i < quanti; i++)
                {
                    var p = o + new Vector3(R() * Campo, 0f, R() * Campo);
                    float g = R() * 360f, s = scala * (0.8f + R() * 0.5f);
                    if (Coltivato(p, dalBordo)) Metti(nome, p, g, s);
                }
            }
            switch (uso)
            {
                case Uso.Vigna:
                    if (CountrysideGenerator.Sorte(cx, cz, 9) < 0.5f) Filari("vigna_alberello", 2.4f, 112f, 0.03f); else Filari("vigna_filare", 3f, 112f, 0.01f);
                    break;
                case Uso.Orto:
                    // due orti affiancati al centro del campo, uno spaventapasseri fra i due
                    centro += q * new Vector3(-24f, 0f, 0f);
                    Filari("orto_carciofi", 1.6f, 20f, 0.02f);
                    centro += q * new Vector3(48f, 0f, 0f);
                    Filari("orto_pomodori", 1.9f, 20f, 0.02f);
                    centro -= q * new Vector3(24f, 0f, 0f);
                    if (Coltivato(centro, 13f)) Metti("spaventapasseri", centro, R() * 360f);
                    break;
                case Uso.Fieno:
                    for (float x = -66f; x <= 66f; x += 22f)
                        for (float z = -66f; z <= 66f; z += 22f)
                        {
                            Vector3 p = centro + q * new Vector3(x + R() * 8f, 0f, z + R() * 8f);
                            float g = CountrysideGenerator.Sorte(cx, cz, 3) * 90f + R() * 24f;
                            if (R() < 0.7f && Coltivato(p, 12f)) Metti("balla_fieno", p, g);
                        }
                    Vector3 pila = centro + q * new Vector3(11f, 0f, 11f);
                    if (R() < 0.5f && Coltivato(pila, 12f)) Metti("balle_pila", pila, q.eulerAngles.y);
                    Sparsi("erba_fiorita", 90, 3f, 0.6f);
                    break;
                case Uso.Fiorito: Sparsi("erba_fiorita", 420, 3f, 1f); break;
                case Uso.Arato: Sparsi("erba_secca", 25, 3f, 0.8f); break;
                case Uso.Uliveto: Sparsi("erba_fiorita", 60, 3f, 0.8f); Sparsi("erba_secca", 60, 3f, 0.8f); break;
            }

            // --- bordo delle strade e terre non coltivate
            for (int i = 0; i < 160; i++)
            {
                var p = o + new Vector3(R() * Campo, 0f, R() * Campo);
                float r = R(), r2 = R(), g = R() * 360f;
                float strada = m_vicinoStrada ? m_world.DistanceToNearestRoad(new Vector2(p.x, p.z), out _) : 999f;
                bool ciglio = strada > 4.2f && strada < 8f;
                int classe = Suolo.Classe(p.x, p.z);
                bool brulla = classe == Suolo.Incolto || classe == Suolo.Macchia || classe == Suolo.Terra;
                if ((!ciglio && !brulla) || classe == Suolo.Spiaggia || !Sgombro(p, 2f) || !Libero(p, 4.2f)) continue;
                if (r < (ciglio ? 0.16f : classe == Suolo.Terra ? 0.03f : 0.07f)) Metti("fico_india_" + (1 + rng.Next(3)), p, g, 0.8f + r2 * 0.6f);
                else if (r < (ciglio ? 0.22f : 0.1f)) Metti("agave_1", p, g, 0.8f + r2 * 0.6f);
                else if (r < 0.75f) Metti(r2 < 0.4f ? "erba_fiorita" : "erba_secca", p, g, 0.8f + r2 * 0.6f);
            }
        }

        // ---- collider: tutte le scatole del campo in una mesh sola

        static readonly int[] s_facce = { 0, 2, 3, 0, 3, 1, 4, 5, 7, 4, 7, 6, 0, 1, 5, 0, 5, 4, 2, 6, 7, 2, 7, 3, 0, 4, 6, 0, 6, 2, 1, 3, 7, 1, 7, 5 };

        void Solidi(Vector2Int k, Cella c)
        {
            var v = new List<Vector3>();
            var t = new List<int>();
            foreach (var kv in c.cose)
            {
                var s = m_forme[kv.Key].scatole;
                if (s == null) continue;
                foreach (var m in kv.Value)
                    for (int i = 0; i + 5 < s.Count; i += 6)
                    {
                        int o = v.Count;
                        for (int n = 0; n < 8; n++)
                            v.Add(m.MultiplyPoint3x4(new Vector3(s[i] + ((n & 1) - 0.5f) * s[i + 3], s[i + 1] + ((n >> 1 & 1) - 0.5f) * s[i + 4], s[i + 2] + ((n >> 2) - 0.5f) * s[i + 5])));
                        foreach (int f in s_facce) t.Add(o + f);
                    }
            }
            var go = c.solido = new GameObject($"Campo solido {k.x},{k.y}");
            go.transform.SetParent(transform, false);
            go.transform.position = Vector3.zero;
            if (v.Count == 0) return;
            var mesh = new Mesh { name = "campo_urto" };
            if (v.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.SetVertices(v);
            mesh.SetTriangles(t, 0);
            go.AddComponent<MeshCollider>().sharedMesh = mesh;
        }

        static void ViaSolido(Cella c)
        {
            if (c.solido == null) return;
            var mc = c.solido.GetComponent<MeshCollider>();
            if (mc != null) Destroy(mc.sharedMesh);
            Destroy(c.solido);
            c.solido = null;
        }

        void OnDestroy() { foreach (var c in m_celle.Values) ViaSolido(c); }

        // ---- ogni fotogramma

        void Update()
        {
            var cam = Camera.main;
            if (cam == null || m_world == null || !m_world.IsBuilt) return;
            Vector3 cp = cam.transform.position;
            Aggiorna(cp);
            GeometryUtility.CalculateFrustumPlanes(cam, m_piani);
            float ombra = QualitySettings.shadowDistance + 10f;
            foreach (var c in m_celle.Values)
            {
                if (c.cose.Count == 0) continue;
                float d = Mathf.Sqrt(c.bounds.SqrDistance(cp));
                if (d > 640f || !GeometryUtility.TestPlanesAABB(m_piani, c.bounds)) continue;
                foreach (var kv in c.cose)
                {
                    var f = m_forme[kv.Key];
                    if (d <= f.distanza) (f.ombre && d < ombra ? f.vicine : f.lontane).AddRange(kv.Value);
                }
            }
            foreach (var f in m_forme) { Disegna(f, f.vicine, cp, true); Disegna(f, f.lontane, cp, false); }
        }

        static void Disegna(Forma f, List<Matrix4x4> l, Vector3 cp, bool ombre)
        {
            if (l.Count == 0) return;
            foreach (var (mesh, mat) in f.pezzi)
            {
                var rp = new RenderParams(mat)
                {
                    worldBounds = new Bounds(cp, Vector3.one * 1700f), receiveShadows = true,
                    shadowCastingMode = ombre ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off,
                };
                for (int s = 0; s < l.Count; s += 1023) Graphics.RenderMeshInstanced(rp, mesh, 0, l, Mathf.Min(1023, l.Count - s), s);
            }
            l.Clear();
        }

        /// <summary>Butta i campi lontani e ne crea al massimo uno per fotogramma, dal più vicino.</summary>
        void Aggiorna(Vector3 cp)
        {
            var qui = CellaDi(cp);
            m_via.Clear();
            foreach (var kv in m_celle)
            {
                int r = Mathf.Max(Mathf.Abs(kv.Key.x - qui.x), Mathf.Abs(kv.Key.y - qui.y));
                if (r > RaggioGrandi + 1 || (kv.Value.piccoli && r > RaggioPiccoli + 1)) m_via.Add(kv.Key);   // i grandi si rifanno, se servono
                else if (kv.Value.solido != null && Mathf.Sqrt(kv.Value.bounds.SqrDistance(cp)) > DistanzaUrto + 40f) ViaSolido(kv.Value);
            }
            foreach (var k in m_via) { ViaSolido(m_celle[k]); m_celle.Remove(k); }

            for (int r = 0; r <= RaggioGrandi; r++)
                for (int dz = -r; dz <= r; dz++)
                    for (int dx = -r; dx <= r; dx++)
                    {
                        if (Mathf.Max(Mathf.Abs(dx), Mathf.Abs(dz)) != r) continue;
                        var k = new Vector2Int(qui.x + dx, qui.y + dz);
                        if (!m_celle.TryGetValue(k, out var c))
                        {
                            float q = Rilievo.Quota((k.x + 0.5f) * Campo, (k.y + 0.5f) * Campo);
                            m_celle[k] = m_qui = c = new Cella { bounds = new Bounds(new Vector3((k.x + 0.5f) * Campo, q + 4f, (k.y + 0.5f) * Campo), new Vector3(Campo + 24f, 60f, Campo + 24f)) };
                            Grandi(k.x, k.y);
                            return;
                        }
                        if (r <= RaggioPiccoli && !c.piccoli)
                        {
                            c.piccoli = true;
                            m_qui = c;
                            Piccoli(k.x, k.y);
                            return;
                        }
                        if (r <= 1 && c.solido == null && Mathf.Sqrt(c.bounds.SqrDistance(cp)) < DistanzaUrto) { Solidi(k, c); return; }
                    }
        }
    }
}
