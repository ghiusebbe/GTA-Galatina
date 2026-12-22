using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Che cosa c'è nei campi (Campi.cs dice dove sono): vigne, orti, serre, pannelli solari, balle di fieno, papaveri,
    /// casolari, pozzi, menhir, dolmen e specchie, fichi d'India ed erba lungo i muretti (MurettiCampi), pali della luce
    /// lungo le strade. Esiste solo attorno alla camera: zone da 160 m create e buttate mentre ci si sposta e sempre
    /// uguali, perché il caso dipende dal campo; un campo è della zona dove sta il suo centro. I pezzi grandi si creano da
    /// lontano, quelli piccoli a ridosso; i collider (una mesh di scatole per zona) solo attorno al giocatore. I modelli
    /// sono in Resources/Salento/Props, fatti da Tools/modelli/campagna_arredi.py.
    /// </summary>
    public class Colture : MonoBehaviour
    {
        const float Zona = 160f;
        const int RaggioGrandi = 4, RaggioPiccoli = 2;   // zone attorno a quella della camera: 640 e 320 m
        const float DistanzaUrto = 60f;                  // dal bordo della zona
        const float Intera = 25600f;                     // m²: le quantità qui sotto sono per un campo così
        const float DaiLuoghi = 75f;                     // cose solide attorno ai luoghi fuori paese: come MurettiCampi, lì si gioca

        /// <summary>Che cosa si coltiva in un seminativo; fino a Fieno il campo è pieno e non ha alberi in mezzo.</summary>
        public enum Uso { Vigna, Orto, Serre, Solare, Fieno, Fiorito, Arato, Uliveto }

        // ---- che cosa c'è in un campo (lo sa anche CountrysideGenerator, per non piantarci sopra gli alberi)

        public static Uso UsoDi(in Campi.Campo c)
        {
            if (!c.seminativo) return Uso.Uliveto;
            float s = c.Caso(4);
            // oltre 0,62 lo shader del terreno lo dipinge verde (grano, foraggio)
            if (c.tinta > 0.62f) return s < 0.45f ? Uso.Fieno : Uso.Fiorito;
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
        /// <param name="bordo">metri dal confine della contrada, da Campi.Ognuno</param>
        public static bool Punto(SalentoWorld world, in Campi.Campo c, System.Func<Vector2, float> bordo, out Vector3 p, out float raggio, out string nome, out float giro)
        {
            nome = null; raggio = 0f; giro = 0f;
            Vector2 q = c.Punto((c.Caso(6) - 0.5f) * 1.2f * c.mezzoU, (c.Caso(7) - 0.5f) * 1.2f * c.mezzoV);
            p = new Vector3(q.x, 0f, q.y);
            int classe = Suolo.Classe(p.x, p.z);
            var scelta = classe == Suolo.Coltura || classe == Suolo.Terra ? s_neiCampi : classe == Suolo.Incolto || classe == Suolo.Macchia ? s_nelleMacchie : null;
            if (scelta == null) return false;
            float s = c.Caso(5) * Intera / c.Area;
            foreach (var v in scelta)
            {
                if ((s -= v.quota) >= 0f) continue;
                nome = v.nome; raggio = v.raggio;
                break;
            }
            if (nome == null) return false;
            Uso uso = UsoDi(c);
            if (uso == Uso.Serre || uso == Uso.Solare) return false;
            // nei campi stretti le cose grosse stanno in mezzo, se ci stanno
            float largo = c.mezzoV - raggio - 3f, b = Vector2.Dot(q - c.centro, c.v);
            if (largo < 0f) return false;
            q += c.v * (Mathf.Clamp(b, -largo, largo) - b);
            p = new Vector3(q.x, 0f, q.y);
            if (c.Interno(q) < raggio + 2.9f || bordo(q) < raggio + 6f) return false;
            giro = Direzione(c.u) + 90f * Mathf.Floor(c.Caso(8) * 4f);
            var p2 = new Vector2(p.x, p.z);
            if (!world.IsOnLand(p) || world.IsInsideAnyTown(p2, 30f + raggio) || world.IsInsidePoiClearance(p2, 12f + raggio) || world.PoiVicino(p2, 20f)) return false;
            if (world.DistanceToNearestRoad(p2, out _) < raggio + 10f) return false;         // a 9 m dalla strada ci sono i cartelloni
            for (int i = 0; i < 4; i++)
            {
                var a = new Vector3(p.x + (i % 2 * 2 - 1) * (raggio + 2f), 0f, p.z + (i / 2 * 2 - 1) * (raggio + 2f));
                if (!world.IsOnLand(a) || world.IsInsidePoiClearance(new Vector2(a.x, a.z), 0f)) return false;
            }
            foreach (var l in Luoghi(world)) if ((l.p - p2).sqrMagnitude < l.r * l.r) return false;
            // in pendenza un muro resterebbe per aria: le fondamenta arrivano a un metro e mezzo
            float lo = float.MaxValue, hi = float.MinValue;
            for (int i = 0; i < 9; i++)
            {
                float alto = Rilievo.Quota(p.x + (i % 3 - 1) * raggio * 0.8f, p.z + (i / 3 - 1) * raggio * 0.8f);
                lo = Mathf.Min(lo, alto); hi = Mathf.Max(hi, alto);
            }
            return hi - lo < (raggio > 5f ? 1.2f : 0.5f);
        }

        /// <summary>I gradi (attorno a y) di chi guarda lungo d.</summary>
        static float Direzione(Vector2 d) => Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg;

        static SalentoWorld s_mondo;
        static List<(Vector2 p, float r)> s_luoghi;

        /// <summary>I luoghi fuori paese, col giro da tenere sgombro da cose contro cui si sbatte.</summary>
        static List<(Vector2 p, float r)> Luoghi(SalentoWorld world)
        {
            if (s_mondo == world && s_luoghi != null) return s_luoghi;
            s_mondo = world; s_luoghi = new List<(Vector2, float)>();
            foreach (var poi in world.Data.pois)
            {
                if (!world.TryGetPoi(poi.id, out var c, out _)) continue;
                var p = new Vector2(c.x, c.z);
                if (!world.IsInsideAnyTown(p)) s_luoghi.Add((p, DaiLuoghi + poi.clearRadius));
            }
            return s_luoghi;
        }

        // ---- le forme

        class Forma { public List<(Mesh mesh, Material mat)> pezzi; public List<float> scatole; public float distanza; public bool ombre; public readonly List<Matrix4x4> vicine = new List<Matrix4x4>(), lontane = new List<Matrix4x4>(); }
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
        Campi m_campi;
        Cella m_qui;

        class Podere { public Campi.Campo c; public System.Func<Vector2, float> bordo; public bool punto; public Vector3 p; public float raggio, giro; public string nome; }
        readonly HashSet<Vector2Int> m_contrade = new HashSet<Vector2Int>();       // già divise in zone
        readonly Dictionary<Vector2Int, List<Podere>> m_poderi = new Dictionary<Vector2Int, List<Podere>>();
        readonly Dictionary<Vector2Int, List<Campi.Muro>> m_muri = new Dictionary<Vector2Int, List<Campi.Muro>>();

        void Aggiungi(PropLibrary lib, string nome, float distanza, bool ombre)
        {
            var pezzi = lib.Pezzi(nome);
            if (pezzi == null) return;
            m_indice[nome] = m_forme.Count;
            foreach (var (_, mat) in pezzi) mat.enableInstancing = true;
            m_forme.Add(new Forma { pezzi = pezzi, scatole = lib.Scatole(nome), distanza = distanza, ombre = ombre });
        }

        public void Init(SalentoWorld world, PropLibrary lib, Campi campi)
        {
            m_world = world; m_campi = campi;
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
                        if (m_campi.DallaStradella(p2) < 3f) continue;       // non in mezzo a una stradella: il filo la scavalca
                        p = Rilievo.Su(p);
                        var k = CellaDi(p);
                        if (!m_pali.TryGetValue(k, out var l)) m_pali[k] = l = new List<(Vector3, float, Vector3)>();
                        if (prima.HasValue && (prima.Value - p).magnitude < 100f)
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

        static Vector2Int CellaDi(Vector3 p) => new Vector2Int(Mathf.FloorToInt(p.x / Zona), Mathf.FloorToInt(p.z / Zona));

        // ---- riempimento

        void Metti(string nome, Matrix4x4 m)
        {
            if (!m_indice.TryGetValue(nome, out int i)) return;
            if (!m_qui.cose.TryGetValue(i, out var l)) m_qui.cose[i] = l = new List<Matrix4x4>();
            l.Add(m);
            m_qui.bounds.Encapsulate(new Bounds(m.GetColumn(3), new Vector3(32f, 16f, 32f)));   // un campo sborda dalla sua zona
        }

        void Metti(string nome, Vector3 p, float giro, float scala = 1f)
            => Metti(nome, Matrix4x4.TRS(Rilievo.A(p), Quaternion.Euler(0f, giro, 0f), Vector3.one * scala));

        /// <summary>Un pezzo lungo disteso fra due punti, che segue la pendenza (lungo = metri del modello).</summary>
        void Stendi(string nome, Vector3 a, Vector3 b, float lungo)
        {
            a = Rilievo.A(a); b = Rilievo.A(b);
            Vector3 d = b - a;
            Metti(nome, Matrix4x4.TRS((a + b) * 0.5f, Quaternion.LookRotation(d), new Vector3(1f, 1f, d.magnitude / lungo)));
        }

        /// <summary>I campi e i muretti di una zona. Le contrade che ci arrivano si dividono fra le zone una volta per tutte.</summary>
        List<Podere> Poderi(Vector2Int k)
        {
            var contrada = Campi.ContradaDi(new Vector2((k.x + 0.5f) * Zona, (k.y + 0.5f) * Zona));
            for (int dz = -2; dz <= 2; dz++)
            for (int dx = -2; dx <= 2; dx++)
            {
                var c = new Vector2Int(contrada.x + dx, contrada.y + dz);
                if (!m_contrade.Add(c)) continue;
                m_campi.Ognuno(c.x, c.y, (campo, bordo) =>
                {
                    var o = new Podere { c = campo, bordo = bordo };
                    o.punto = Punto(m_world, campo, bordo, out o.p, out o.raggio, out o.nome, out o.giro);
                    In(m_poderi, campo.centro, o);
                });
                var muri = new List<Campi.Muro>();
                m_campi.Muri(c.x, c.y, muri);
                foreach (var muro in muri) In(m_muri, (muro.a + muro.b) * 0.5f, muro);
            }
            return m_poderi.TryGetValue(k, out var l) ? l : s_nessuno;
        }
        static readonly List<Podere> s_nessuno = new List<Podere>();

        static void In<T>(Dictionary<Vector2Int, List<T>> zone, Vector2 p, T cosa)
        {
            var z = CellaDi(new Vector3(p.x, 0f, p.y));
            if (!zone.TryGetValue(z, out var l)) zone[z] = l = new List<T>();
            l.Add(cosa);
        }

        static System.Random Dadi(int id, int seme) => new System.Random(id ^ seme * 83492791);

        bool m_vicinoStrada, m_vicinoPaese, m_vicinoLuogo;
        readonly List<(Vector2 p, float r)> m_sgombri = new List<(Vector2, float)>();

        /// <summary>Controlli costosi una volta per tutto quello che sta entro r da c: punto per punto solo dove servono.</summary>
        void Vicinanze(Vector2 c, float r)
        {
            m_vicinoStrada = m_world.DistanceToNearestRoad(c, out _) < r + 10f;
            m_vicinoPaese = m_world.IsInsideAnyTown(c, 31f + r);
            // le sagome (un parco) possono entrare nel campo solo da un angolo: si guarda a scacchi di 40 m
            m_vicinoLuogo = m_world.IsInsidePoiClearance(c, 9f + r);
            int n = Mathf.CeilToInt(r / 40f);
            for (int z = -n; z <= n && !m_vicinoLuogo; z++)
                for (int x = -n; x <= n && !m_vicinoLuogo; x++)
                    m_vicinoLuogo = m_world.IsInsidePoiClearance(c + new Vector2(x, z) * 40f, 0f);
            m_sgombri.Clear();
            foreach (var l in Luoghi(m_world)) if ((l.p - c).sqrMagnitude < (l.r + r) * (l.r + r)) m_sgombri.Add(l);
        }

        /// <summary>Terra libera, a 'strada' metri dalle carreggiate; fuori da paesi e luoghi. 'solido': ci si sbatte contro.</summary>
        bool Libero(Vector3 p, float strada, bool solido = false)
        {
            var p2 = new Vector2(p.x, p.z);
            if (solido) foreach (var l in m_sgombri) if ((l.p - p2).sqrMagnitude < l.r * l.r) return false;
            return m_world.IsOnLand(p) && !Spiagge.Asciutta(p.x, p.z) && (!m_vicinoLuogo || FuoriDaiLuoghi(p2)) && !(m_vicinoStrada && m_world.DistanceToNearestRoad(p2, out _) < strada)
                && !(m_vicinoPaese && m_world.IsInsideAnyTown(p2, 30f));
        }

        /// <summary>Lontano 6 m dai luoghi; le sagome (clearArea) non hanno margine: si guarda anche tutto attorno.</summary>
        bool FuoriDaiLuoghi(Vector2 p)
        {
            for (int i = 0; i < 4; i++)
                if (m_world.IsInsidePoiClearance(p + new Vector2(i % 2 * 2 - 1, i / 2 * 2 - 1) * 4f, 2f)) return false;
            return !m_world.IsInsidePoiClearance(p, 6f);
        }

        /// <summary>Si può coltivare: dentro il campo, lontano 'orlo' metri dai muretti e dagli alberi dei filari.</summary>
        bool Coltivato(Podere o, Vector3 p, float orlo, bool solido = false)
        {
            var p2 = new Vector2(p.x, p.z);
            return o.c.Interno(p2, 6f) > orlo && o.bordo(p2) > orlo + 3.4f && Suolo.Classe(p.x, p.z) == Suolo.Coltura
                && (!o.punto || (p - o.p).sqrMagnitude > (o.raggio + 3f) * (o.raggio + 3f)) && Libero(p, 7f, solido);
        }

        static Vector3 Su(Vector2 p) => new Vector3(p.x, 0f, p.y);
        static float Giro(in Campi.Campo c) => Mathf.Sqrt(c.mezzoU * c.mezzoU + c.mezzoV * c.mezzoV);

        /// <summary>Quello che si vede da lontano: casolari e simili, serre, pannelli, pali.</summary>
        void Grandi(Vector2Int k)
        {
            if (m_pali.TryGetValue(k, out var pali))
                foreach (var (p, giro, dopo) in pali)
                {
                    Metti("palo_luce", Matrix4x4.TRS(p, Quaternion.Euler(0f, giro, 0f), Vector3.one));
                    if (dopo == Vector3.zero) continue;
                    Vector3 d = dopo - p;
                    Metti("filo_luce", Matrix4x4.TRS(p + Vector3.up * 7.9f, Quaternion.LookRotation(d), new Vector3(1f, 0.9f, d.magnitude)));
                }
            foreach (var o in Poderi(k))
            {
                if (o.punto) Casa(o);
                var uso = UsoDi(o.c);
                if (uso == Uso.Serre) Serre(o); else if (uso == Uso.Solare) Pannelli(o);
            }
        }

        /// <summary>Il pezzo grosso del campo e, se è un casolare, quello che gli sta attorno.</summary>
        void Casa(Podere o)
        {
            var rng = Dadi(o.c.id, 21);
            float R() => (float)rng.NextDouble();
            Vector3 pp = o.p;
            float g = o.giro, raggio = o.raggio;
            Metti(o.nome, pp, g);
            if (!o.nome.StartsWith("casolare")) return;
            Quaternion q = Quaternion.Euler(0f, g, 0f);
            // fichi d'India dietro, la legna, le cassette, il traìno; nel rudere ci cresce il fico
            Metti("fico_india_2", o.nome == "casolare_2" ? pp + q * new Vector3(1.2f, 0f, 0.6f) : pp + q * new Vector3(-3f, 0f, raggio - 2.5f), R() * 360f, 1.2f);
            Metti("fico_india_" + (1 + rng.Next(3)), pp + q * new Vector3(2.5f, 0f, raggio - 2f), R() * 360f);   // tutto entro raggio + 2, che Punto ha controllato
            if (o.nome == "casolare_2") return;
            if (R() < 0.6f) Metti("catasta_legna", pp + q * new Vector3(-raggio + 1f, 0f, -2.5f), g + 90f);
            if (R() < 0.5f) Metti("cassette_olive", pp + q * new Vector3(4f, 0f, -raggio + 4f), g + R() * 30f);
            if (R() < 0.3f) Metti("traino", pp + q * new Vector3(-3.5f, 0f, -raggio - 1f), g + 50f + R() * 80f);
        }

        /// <summary>Serre in fila lungo il campo. Di traverso alla pendenza una serra da 8 m resterebbe storta: solo dov'è quasi piano.</summary>
        void Serre(Podere o)
        {
            var c = o.c;
            Vicinanze(c.centro, Giro(c));
            for (float b = 10.5f - c.mezzoV; b < c.mezzoV; b += 10.5f)
                for (float a = 21f - c.mezzoU; a < c.mezzoU; a += 36f)
                {
                    bool ok = true;
                    for (int i = 0; i < 6 && ok; i++) ok = Coltivato(o, Su(c.Punto(a + (i / 2 - 1) * 15f, b + (i % 2 * 2 - 1) * 4f)), 4.5f, true);
                    if (!ok) continue;
                    float Q(float da, float db) { Vector2 p = c.Punto(a + da, b + db); return Rilievo.Quota(p.x, p.y); }
                    if (Mathf.Abs(Q(0f, -4f) - Q(0f, 4f)) < 0.5f && Mathf.Abs(Q(0f, 0f) - (Q(-15f, 0f) + Q(15f, 0f)) * 0.5f) < 0.4f)
                        Stendi("serra", Su(c.Punto(a - 15f, b)), Su(c.Punto(a + 15f, b)), 30f);
                }
        }

        /// <summary>Pannelli solari in file verso sud, comunque sia girato il campo, con una corsia in mezzo.</summary>
        void Pannelli(Podere o)
        {
            float r = Giro(o.c);
            Vicinanze(o.c.centro, r);
            for (int ix = -Mathf.CeilToInt(r / 10.2f); ix <= r / 10.2f; ix++)
                for (float z = -r; z < r; z += 6.5f)
                {
                    if (ix == 0) continue;
                    var c = Su(o.c.centro) + new Vector3(ix * 10.2f, 0f, z);
                    bool ok = true;
                    for (int i = 0; i < 6 && ok; i++) ok = Coltivato(o, c + new Vector3((i / 2 - 1) * 5f, 0f, (i % 2 * 2 - 1) * 1.5f), 4.5f, true);
                    if (!ok) continue;
                    Vector3 a = Rilievo.A(c - Vector3.right * 5f), b = Rilievo.A(c + Vector3.right * 5f);
                    if (Mathf.Abs(Rilievo.Quota(c.x, c.z - 1.5f) - Rilievo.Quota(c.x, c.z + 1.5f)) > 0.5f || Mathf.Abs(a.y - b.y) > 1.5f) continue;
                    Metti("pannelli_solari", Matrix4x4.TRS((a + b) * 0.5f, Quaternion.Euler(0f, 0f, Mathf.Atan2(b.y - a.y, b.x - a.x) * Mathf.Rad2Deg), Vector3.one));
                }
        }

        /// <summary>Quello che conta da vicino: filari, balle, fichi d'India, erba.</summary>
        void Piccoli(Vector2Int k)
        {
            var poderi = Poderi(k);
            if (m_muri.TryGetValue(k, out var muri)) foreach (var muro in muri) LungoIlMuro(muro);
            foreach (var o in poderi) Coltiva(o);
            Incolti(k);
        }

        /// <summary>Lungo i muretti: fichi d'India a macchie, erba alta, qualche agave. Mai sulla stradella.</summary>
        void LungoIlMuro(Campi.Muro muro)
        {
            float len = (muro.b - muro.a).magnitude;
            Vector2 d = (muro.b - muro.a) / len, lato = new Vector2(-d.y, d.x);
            Vicinanze((muro.a + muro.b) * 0.5f, len * 0.5f + 3f);
            var rng = Dadi(muro.linea * 31 + Mathf.RoundToInt(muro.a.x * 7f) + Mathf.RoundToInt(muro.a.y * 13f), 22);
            float R() => (float)rng.NextDouble();
            for (float t = 3f; t < len - 1f; t += 6f)
            {
                float r = R(), r2 = R(), r3 = R(), r4 = R();
                int quale = 1 + rng.Next(3);
                Vector2 m = muro.a + d * t, fuori = lato * (r < 0.5f ? -1f : 1f);
                bool macchia = Mathf.PerlinNoise(m.x * 0.02f + 31f, m.y * 0.02f + 77f) > 0.58f, fico = r3 < (macchia ? 0.6f : 0.03f), agave = r3 > 0.975f;
                if (!fico && r3 <= 0.45f) continue;
                Vector2 p2 = m + fuori * (fico ? 1.3f + r4 : agave ? 1.6f : 0.8f + r4 * 0.8f);
                Vector3 p = Su(p2);
                if (Suolo.Classe(p.x, p.z) != Suolo.Coltura || m_campi.DallaStradella(p2) < 4.2f || !Libero(p, 4.5f, fico)) continue;
                if (fico) Metti("fico_india_" + quale, p, r2 * 360f, 0.85f + r4 * 0.7f);
                else if (agave) Metti("agave_1", p, r2 * 360f, 0.8f + r4 * 0.6f);
                else Metti(r3 > 0.75f ? "erba_fiorita" : "erba_secca", p, r2 * 360f, 0.8f + r4 * 0.6f);
            }
        }

        void Coltiva(Podere o)
        {
            var c = o.c;
            var rng = Dadi(c.id, 23);
            float R() => (float)rng.NextDouble();
            Vicinanze(c.centro, Giro(c));
            float lungo = Direzione(c.u);

            // file lungo il campo, a pezzi da 8 m, fra a0 e a1
            void Filari(string nome, float passo, float manca, float a0, float a1, float mezzoB, bool solido = false)
            {
                int file = Mathf.FloorToInt(mezzoB / passo);
                for (int i = -file; i <= file; i++)
                    for (float a = a0; a + 8f <= a1; a += 8f)
                    {
                        if (R() < manca) continue;
                        Vector3 p = Su(c.Punto(a, i * passo)), q = Su(c.Punto(a + 8f, i * passo));
                        if (Coltivato(o, p, 5f, solido) && Coltivato(o, q, 5f, solido)) Stendi(nome, p, q, 8f);
                    }
            }
            void Sparsi(string nome, float quanti, float dalBordo, float scala)
            {
                for (int i = Mathf.RoundToInt(quanti * c.Area / Intera); i > 0; i--)
                {
                    var p = Su(c.Punto((R() * 2f - 1f) * c.mezzoU, (R() * 2f - 1f) * c.mezzoV));
                    float g = R() * 360f, s = scala * (0.8f + R() * 0.5f);
                    if (Coltivato(o, p, dalBordo)) Metti(nome, p, g, s);
                }
            }
            switch (UsoDi(c))
            {
                case Uso.Vigna:
                    if (c.Caso(9) < 0.5f) Filari("vigna_alberello", 2.4f, 0.03f, -c.mezzoU, c.mezzoU, c.mezzoV); else Filari("vigna_filare", 3f, 0.01f, -c.mezzoU, c.mezzoU, c.mezzoV, true);
                    break;
                case Uso.Orto:
                    // due orti uno dopo l'altro in mezzo al campo, uno spaventapasseri fra i due
                    Filari("orto_carciofi", 1.6f, 0.02f, -43f, -3f, 20f);
                    Filari("orto_pomodori", 1.9f, 0.02f, 3f, 43f, 20f);
                    if (Coltivato(o, Su(c.centro), 5f)) Metti("spaventapasseri", Su(c.centro), R() * 360f);
                    break;
                case Uso.Fieno:
                    for (float a = 11f; a < c.mezzoU * 2f; a += 22f)
                        for (float b = 11f; b < c.mezzoV * 2f; b += 22f)
                        {
                            Vector3 p = Su(c.Punto(a - c.mezzoU + R() * 8f - 4f, b - c.mezzoV + R() * 8f - 4f));
                            float g = lungo + R() * 24f;
                            if (R() < 0.7f && (p - Su(c.centro)).sqrMagnitude > 25f && Coltivato(o, p, 4f, true)) Metti("balla_fieno", p, g);
                        }
                    if (R() < 0.25f && Coltivato(o, Su(c.centro), 6f, true)) Metti("balle_pila", Su(c.centro), lungo);
                    Sparsi("erba_fiorita", 90, 2f, 0.6f);
                    break;
                case Uso.Fiorito: Sparsi("erba_fiorita", 420, 2f, 1f); break;
                case Uso.Arato: Sparsi("erba_secca", 25, 2f, 0.8f); break;
                case Uso.Uliveto: Sparsi("erba_fiorita", 60, 2f, 0.8f); Sparsi("erba_secca", 60, 2f, 0.8f); break;
            }
        }

        /// <summary>Bordo delle strade e terre non coltivate.</summary>
        void Incolti(Vector2Int k)
        {
            var rng = Dadi(k.x * 73856093 ^ k.y * 19349663, 24);
            float R() => (float)rng.NextDouble();
            Vicinanze(new Vector2((k.x + 0.5f) * Zona, (k.y + 0.5f) * Zona), Zona * 0.72f);
            bool Sgombro(Vector3 p)
            {
                for (int dz = -1; dz <= 1; dz++)
                    for (int dx = -1; dx <= 1; dx++)
                        if (m_poderi.TryGetValue(new Vector2Int(k.x + dx, k.y + dz), out var l))
                            foreach (var o in l) if (o.punto && (p - o.p).sqrMagnitude < (o.raggio + 2f) * (o.raggio + 2f)) return false;
                return true;
            }
            for (int i = 0; i < 160; i++)
            {
                var p = new Vector3((k.x + R()) * Zona, 0f, (k.y + R()) * Zona);
                float r = R(), r2 = R(), g = R() * 360f;
                int quale = 1 + rng.Next(3);
                float strada = m_vicinoStrada ? m_world.DistanceToNearestRoad(new Vector2(p.x, p.z), out _) : 999f;
                bool ciglio = strada > 4.2f && strada < 8f;
                int classe = Suolo.Classe(p.x, p.z);
                bool brulla = classe == Suolo.Incolto || classe == Suolo.Macchia || classe == Suolo.Terra;
                bool fico = r < (ciglio ? 0.16f : classe == Suolo.Terra ? 0.03f : 0.07f);
                if ((!ciglio && !brulla) || classe == Suolo.Spiaggia || r >= 0.75f || !Libero(p, 4.2f, fico) || !Sgombro(p) || m_campi.DallaStradella(new Vector2(p.x, p.z)) < 5f) continue;
                if (fico) Metti("fico_india_" + quale, p, g, 0.8f + r2 * 0.6f);
                else if (r < (ciglio ? 0.22f : 0.1f)) Metti("agave_1", p, g, 0.8f + r2 * 0.6f);
                else Metti(r2 < 0.4f ? "erba_fiorita" : "erba_secca", p, g, 0.8f + r2 * 0.6f);
            }
        }

        // ---- collider: tutte le scatole della zona in una mesh sola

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
            var go = c.solido = new GameObject($"Colture solide {k.x},{k.y}");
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

        /// <summary>Butta le zone lontane e ne crea al massimo una per fotogramma, dalla più vicina.</summary>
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
                            float q = Rilievo.Quota((k.x + 0.5f) * Zona, (k.y + 0.5f) * Zona);
                            m_celle[k] = m_qui = c = new Cella { bounds = new Bounds(new Vector3((k.x + 0.5f) * Zona, q + 4f, (k.y + 0.5f) * Zona), new Vector3(Zona, 20f, Zona)) };
                            Grandi(k);
                            return;
                        }
                        if (r <= RaggioPiccoli && !c.piccoli)
                        {
                            c.piccoli = true;
                            m_qui = c;
                            Piccoli(k);
                            return;
                        }
                        if (r <= RaggioPiccoli && c.solido == null && Mathf.Sqrt(c.bounds.SqrDistance(cp)) < DistanzaUrto) { Solidi(k, c); return; }
                    }
        }
    }
}
