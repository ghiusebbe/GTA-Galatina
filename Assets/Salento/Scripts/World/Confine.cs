using System.Collections.Generic;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Dove finisce la mappa sulla terra ferma, senza montagne finte: la campagna continua, ma lungo la linea "confine" di
    /// world.json corrono recinzioni di campi fotovoltaici, muri a secco alti, muri di masseria e canali col canneto, uno dopo
    /// l'altro; dove una strada attraversa la linea c'è un cantiere che non finisce mai, e i binari finiscono a un tronchino. Le reti esistono solo attorno alla
    /// camera, sempre uguali. Chi passa lo stesso lo riporta indietro Core/FuoriMappa.cs; le barche virano da sole (Core/Boat.cs).
    /// I pezzi del cantiere li fa Tools/modelli/confine.py.
    /// </summary>
    public class Confine : MonoBehaviour
    {
        public enum Tipo { Rete, MuroSecco, MuroTufo, Canale, Solare }

        /// <summary>Un pezzo dritto del confine, tutto dello stesso tipo. n guarda fuori dalla mappa.</summary>
        class Tratto
        {
            public int id;
            public Vector2 a, b, d, n;
            public float lungo, fondo;      // fondo: metri di campo solare dietro la rete
            public Tipo tipo;
            public bool vuoto = true;       // tutto in mare
            public Varco varco;
        }

        /// <summary>Una strada che attraversa la linea.</summary>
        class Varco { public Vector2 p, dir; public float t, mezza, larga; public RoadData strada; }

        const float Scarto = 13f;           // la linea va un po' a zig zag, come i confini dei poderi
        const float Vista = 620f, Butta = 760f;
        const float DalConfine = 7f;        // fra la rete e i primi pannelli passa la stradina di servizio
        const float Cella = 120f;

        static readonly List<Vector2> s_linea = new List<Vector2>();
        static readonly List<Vector2> s_dentro = new List<Vector2>();       // il giro chiuso attorno alla parte giocabile
        static readonly List<Tratto> s_tratti = new List<Tratto>();
        static readonly Dictionary<Vector2Int, List<Tratto>> s_celle = new Dictionary<Vector2Int, List<Tratto>>();

        /// <summary>C'è una linea di confine? (Non c'è nelle stanze di prova.)</summary>
        public static bool Attivo => s_linea.Count > 1;

        // ------------------------------------------------------------------ la linea

        /// <summary>La linea di world.json in coordinate di gioco. I suoi punti vanno dal mare a nord-est verso ovest e poi verso
        /// sud: la mappa resta a sinistra. Da chiamare prima di tutto il resto; senza dati il confine non c'è.</summary>
        public static void Traccia(SalentoWorldData dati, GeoProjection proiezione)
        {
            s_linea.Clear(); s_dentro.Clear(); s_tratti.Clear(); s_celle.Clear();
            if (dati == null || dati.confine == null || dati.confine.Count < 2) return;

            // un parallelo in gioco è una curva (la mappa è stirata attorno a Galatina): prima fitta, poi a pezzi da 90-210 m
            var fitta = new List<Vector2>();
            for (int i = 0; i + 1 < dati.confine.Count; i++)
                for (int k = 0; k <= 400; k++)
                {
                    if (k == 0 && i > 0) continue;
                    var w = proiezione.ToWorld(dati.confine[i].lat + (dati.confine[i + 1].lat - dati.confine[i].lat) * k / 400.0,
                                               dati.confine[i].lon + (dati.confine[i + 1].lon - dati.confine[i].lon) * k / 400.0);
                    fitta.Add(new Vector2(w.x, w.z));
                }
            var rng = new System.Random(1717);
            float R() => (float)rng.NextDouble();
            s_linea.Add(fitta[0]);
            float manca = 90f + R() * 120f;
            for (int i = 0; i + 1 < fitta.Count; i++)
            {
                Vector2 a = fitta[i], v = fitta[i + 1] - a;
                float len = v.magnitude, fatto = 0f;
                if (len < 1e-3f) continue;
                v /= len;
                for (; len - fatto >= manca; manca = 90f + R() * 120f)
                {
                    fatto += manca;
                    s_linea.Add(a + v * fatto + new Vector2(v.y, -v.x) * ((R() * 2f - 1f) * Scarto));
                }
                manca -= len - fatto;
            }
            s_linea.Add(fitta[fitta.Count - 1]);

            Vector2 p = s_linea[0], q = s_linea[s_linea.Count - 1];
            const float Lontano = 50000f;
            s_dentro.Add(new Vector2(p.x + Lontano, p.y));
            s_dentro.AddRange(s_linea);
            s_dentro.Add(new Vector2(q.x, q.y - Lontano));
            s_dentro.Add(new Vector2(p.x + Lontano, q.y - Lontano));
        }

        /// <summary>Metri oltre il confine; negativi = dentro la mappa, a quella distanza dalla linea.</summary>
        public static float Oltre(Vector2 p)
        {
            if (!Attivo) return -1e9f;
            float d = PolygonUtil.DistanceToPolyline(s_linea, p);
            return PolygonUtil.Contains(s_dentro, p) ? -d : d;
        }

        public static float Oltre(Vector3 p) => Oltre(new Vector2(p.x, p.z));

        /// <summary>Da che parte si rientra, dal punto del confine più vicino a p.</summary>
        public static Vector3 VersoDentro(Vector3 p)
        {
            var p2 = new Vector2(p.x, p.z);
            float meglio = float.MaxValue;
            Vector2 n = Vector2.zero;
            for (int i = 0; i + 1 < s_linea.Count; i++)
            {
                float d = (PolygonUtil.ClosestPointOnSegment(s_linea[i], s_linea[i + 1], p2) - p2).sqrMagnitude;
                if (d >= meglio) continue;
                meglio = d;
                Vector2 v = s_linea[i + 1] - s_linea[i];
                n = new Vector2(-v.y, v.x);
            }
            return new Vector3(n.x, 0f, n.y).normalized;
        }

        /// <summary>Fin dove arriva la linea a nord e a ovest: i lati del rettangolo giocabile (l'aereo torna indietro prima).</summary>
        public static void Estremi(ref float ovest, ref float nord)
        {
            if (!Attivo) return;
            float x = float.MaxValue, z = float.MinValue;
            foreach (var p in s_linea) { x = Mathf.Min(x, p.x); z = Mathf.Max(z, p.y); }
            ovest = Mathf.Max(ovest, x);
            nord = Mathf.Min(nord, z);
        }

        // ------------------------------------------------------------------ che cosa c'è in ogni tratto

        static float Caso(int id, int quale)
        {
            unchecked
            {
                uint h = (uint)id * 2654435761u ^ (uint)quale * 40503u * 977u;
                h ^= h >> 15; h *= 2246822519u; h ^= h >> 13; h *= 3266489917u; h ^= h >> 16;
                return (h & 0xffffff) / 16777216f;
            }
        }

        /// <summary>Sceglie i tipi e trova le strade che attraversano. Dopo terra e strade, prima della campagna (che ci gira attorno).</summary>
        public static void Dividi(SalentoWorld world)
        {
            if (!Attivo) return;
            foreach (var (strada, linea) in world.Roads2D) ScostaGiunti(strada.width, linea);
            for (int i = 0; i + 1 < s_linea.Count; i++)
            {
                Vector2 a = s_linea[i], b = s_linea[i + 1];
                float len = (b - a).magnitude;
                if (len < 1f) continue;
                Vector2 d = (b - a) / len;
                s_tratti.Add(new Tratto { id = s_tratti.Count, a = a, b = b, d = d, n = new Vector2(d.y, -d.x), lungo = len });
            }
            foreach (var (strada, linea) in world.Roads2D) CercaVarchi(strada, linea);

            Tipo prima = Tipo.Rete;
            int solari = 0;      // di fila
            foreach (var t in s_tratti)
            {
                bool intero = true;
                for (int k = 0; k <= 10; k++)
                {
                    Vector2 p = t.a + t.d * (t.lungo * k / 10f);
                    if (!world.IsOnLand(Su(p))) intero = false;
                    else { t.vuoto = false; if (Spiagge.Asciutta(p.x, p.y)) intero = false; }
                }
                if (t.vuoto) continue;
                t.tipo = Scegli(world, t, intero, prima, solari < 3);
                solari = t.tipo == Tipo.Solare ? solari + 1 : 0;
                prima = t.tipo;
                Segna(t);
            }
        }

        static Tipo Scegli(SalentoWorld world, Tratto t, bool intero, Tipo prima, bool pannelli)
        {
            if (!intero || t.varco != null) return Tipo.Rete;
            Vector2 mezzo = (t.a + t.b) * 0.5f;
            int suolo = Suolo.Classe(mezzo.x, mezzo.y);
            float r = Caso(t.id, 1);
            if (suolo != Suolo.Coltura && suolo != Suolo.Terra && suolo != Suolo.Incolto)
                return r < 0.5f == (prima != Tipo.MuroSecco) ? Tipo.MuroSecco : Tipo.Rete;
            t.fondo = 55f + Caso(t.id, 2) * 30f;
            if (r < 0.40f && pannelli && PerPannelli(world, t)) return Tipo.Solare;
            t.fondo = 0f;
            var scelta = r < 0.40f || r > 0.88f ? Tipo.Rete : r < 0.58f ? Tipo.MuroSecco : r < 0.73f ? Tipo.MuroTufo : Tipo.Canale;
            if (scelta == Tipo.Canale && (Mathf.Abs(Rilievo.Quota(Su(t.a)) - Rilievo.Quota(Su(t.b))) > t.lungo * 0.03f || world.DistanceToNearestRoad(mezzo, out _) < t.lungo * 0.5f + 15f)) scelta = Tipo.MuroSecco;
            if (scelta == prima) scelta = scelta == Tipo.MuroSecco ? Tipo.MuroTufo : Tipo.MuroSecco;      // mai due uguali di fila, tranne i pannelli
            return scelta;
        }

        static bool PerPannelli(SalentoWorld world, Tratto t)
        {
            if (t.lungo < 95f) return false;
            float basso = float.MaxValue, alto = float.MinValue;
            for (int i = 0; i < 9; i++)
            {
                Vector2 p = t.a + t.d * (t.lungo * (i % 3) * 0.5f) + t.n * ((DalConfine + t.fondo) * (i / 3) * 0.5f);
                if (!world.IsOnLand(Su(p)) || world.IsInsideAnyTown(p, 40f) || world.LuogoVicino(p, 10f) || world.DistanceToNearestRoad(p, out _) < 12f) return false;
                float q = Rilievo.Quota(p.x, p.y);
                basso = Mathf.Min(basso, q); alto = Mathf.Max(alto, q);
            }
            return alto - basso < 7f;
        }

        /// <summary>Dove il pezzo di strada p-q taglia il lato a-b: s = frazione di p-q, u = metri da a.</summary>
        static bool Taglia(Vector2 p, Vector2 q, Vector2 a, Vector2 b, out float s, out float u)
        {
            Vector2 v = q - p, w = a - p, d = b - a;
            float len = Mathf.Max(d.magnitude, 1e-3f);
            d /= len;
            s = u = 0f;
            float det = v.x * d.y - v.y * d.x;
            if (Mathf.Abs(det) < 1e-4f) return false;
            s = (w.x * d.y - w.y * d.x) / det;
            u = (w.x * v.y - w.y * v.x) / det;
            return s >= 0f && s <= 1f && u >= 0f && u <= len;
        }

        /// <summary>Metà del varco che serve a una strada larga così, presa di traverso.</summary>
        static float MezzoVarco(float larga, Vector2 dir, Vector2 n) => (larga * 0.5f + 1.2f) / Mathf.Max(0.5f, Mathf.Abs(Vector2.Dot(dir, n)));

        /// <summary>Se una strada passa proprio dove due tratti si toccano, il giunto si sposta: il muro del vicino finirebbe sull'asfalto.</summary>
        static void ScostaGiunti(float larga, List<Vector2> linea)
        {
            for (int i = 1; i < linea.Count; i++)
            {
                if (PolygonUtil.Contains(s_dentro, linea[i - 1]) == PolygonUtil.Contains(s_dentro, linea[i])) continue;
                for (int k = 0; k + 1 < s_linea.Count; k++)
                {
                    Vector2 a = s_linea[k], b = s_linea[k + 1];
                    if (!Taglia(linea[i - 1], linea[i], a, b, out _, out float u)) continue;
                    Vector2 d = (b - a).normalized;
                    float serve = MezzoVarco(larga, (linea[i] - linea[i - 1]).normalized, new Vector2(d.y, -d.x)) + 4f;
                    int giunto = u < serve ? k : (b - a).magnitude - u < serve ? k + 1 : -1, verso = giunto == k ? k - 1 : k + 2;
                    if (giunto < 0 || verso < 0 || verso >= s_linea.Count) break;
                    s_linea[giunto] += (s_linea[verso] - s_linea[giunto]).normalized * 30f;
                    s_dentro[giunto + 1] = s_linea[giunto];
                    break;
                }
            }
        }

        static void CercaVarchi(RoadData strada, List<Vector2> linea)
        {
            for (int i = 1; i < linea.Count; i++)
            {
                if (PolygonUtil.Contains(s_dentro, linea[i - 1]) == PolygonUtil.Contains(s_dentro, linea[i])) continue;
                foreach (var t in s_tratti)
                {
                    if (!Taglia(linea[i - 1], linea[i], t.a, t.b, out float s, out float u)) continue;
                    Vector2 dir = (linea[i] - linea[i - 1]).normalized;
                    if (Vector2.Dot(dir, t.n) < 0f) dir = -dir;
                    t.varco = new Varco { p = linea[i - 1] + (linea[i] - linea[i - 1]) * s, dir = dir, t = u, mezza = MezzoVarco(strada.width, dir, t.n), larga = strada.width, strada = strada };
                    break;
                }
            }
        }

        /// <summary>Per il traffico: la parte di strada che si può percorrere, fino al cantiere. Le altre strade tornano come sono.</summary>
        public static List<Vector3> FinoAlCantiere(RoadData strada, List<Vector3> linea)
        {
            if (!s_tratti.Exists(t => t.varco != null && t.varco.strada == strada)) return linea;
            var buona = new List<Vector3>();
            var pezzo = new List<Vector3>();
            foreach (var p in linea)
            {
                if (Oltre(p) < -16f) { pezzo.Add(p); if (pezzo.Count > buona.Count) buona = pezzo; }
                else pezzo = new List<Vector3>();
            }
            return buona;
        }

        // ------------------------------------------------------------------ dove la campagna deve lasciare il posto

        /// <summary>Spessore del tratto verso dentro e verso fuori.</summary>
        static float Fuori(Tratto t) => t.tipo == Tipo.Solare ? DalConfine + t.fondo : t.tipo == Tipo.Canale ? 10.5f : 0.5f;
        static float Dentro(Tratto t) => t.tipo == Tipo.Canale ? 1.5f : 0.5f;

        static void Segna(Tratto t)
        {
            Vector2 min = t.a, max = t.a;
            float fuori = Fuori(t);
            foreach (var p in new[] { t.b, t.a + t.n * fuori, t.b + t.n * fuori }) { min = Vector2.Min(min, p); max = Vector2.Max(max, p); }
            for (int x = Mathf.FloorToInt((min.x - 10f) / Cella); x <= Mathf.FloorToInt((max.x + 10f) / Cella); x++)
                for (int z = Mathf.FloorToInt((min.y - 10f) / Cella); z <= Mathf.FloorToInt((max.y + 10f) / Cella); z++)
                {
                    var k = new Vector2Int(x, z);
                    if (!s_celle.TryGetValue(k, out var l)) s_celle[k] = l = new List<Tratto>();
                    l.Add(t);
                }
        }

        static bool Copre(Tratto t, Vector2 p, float margine)
        {
            Vector2 w = p - t.a;
            float lungo = Vector2.Dot(w, t.d), largo = Vector2.Dot(w, t.n);
            return lungo > -margine && lungo < t.lungo + margine && largo > -Dentro(t) - margine && largo < Fuori(t) + margine;
        }

        /// <summary>Qui (o a meno di 'margine' metri, al massimo 10) c'è già una rete, un muro, un canale o un campo di pannelli.</summary>
        public static bool Occupato(Vector2 p, float margine)
        {
            if (!s_celle.TryGetValue(new Vector2Int(Mathf.FloorToInt(p.x / Cella), Mathf.FloorToInt(p.y / Cella)), out var l)) return false;
            foreach (var t in l) if (Copre(t, p, margine)) return true;
            return false;
        }

        // ------------------------------------------------------------------ attorno alla camera

        class Pezzo { public GameObject go; public MeshBatcher mesh; public int padrone; }
        Pezzo[] m_fatti;
        SalentoWorld m_world;
        SalentoMaterials m_mats;
        PropLibrary m_lib;
        Pezzo m_qui;

        public void Init(SalentoWorld world)
        {
            m_world = world; m_mats = world.Materials;
            m_lib = OsmTownBuilder.Lib(m_mats);
            m_fatti = new Pezzo[s_tratti.Count];
        }

        /// <summary>Un tratto nuovo ogni cinque fotogrammi, dal più vicino; via quelli lontani.</summary>
        void Update()
        {
            if (m_fatti == null || Time.frameCount % 5 != 0) return;
            var cam = Camera.main;
            if (cam == null || !m_world.IsBuilt) return;
            Vector3 cp = cam.transform.position;
            var qui = new Vector2(cp.x, cp.z);
            int scelto = -1;
            float meglio = Vista * Vista;
            for (int i = 0; i < m_fatti.Length; i++)
            {
                var t = s_tratti[i];
                if (t.vuoto) continue;
                float d = (PolygonUtil.ClosestPointOnSegment(t.a, t.b, qui) - qui).sqrMagnitude;
                if (m_fatti[i] != null) { if (d > Butta * Butta) Via(i); }
                else if (d < meglio) { meglio = d; scelto = i; }
            }
            if (scelto >= 0) Costruisci(scelto);
        }

        void Via(int i)
        {
            foreach (var mesh in m_fatti[i].mesh.Meshes) SalentoWorld.SafeDestroy(mesh);
            SalentoWorld.SafeDestroy(m_fatti[i].go);
            PropInstancer.RemoveOwner(m_fatti[i].padrone);
            m_fatti[i] = null;
        }

        void Costruisci(int i)
        {
            var t = s_tratti[i];
            var go = new GameObject("Confine " + i + " " + t.tipo);
            go.transform.SetParent(transform, false);
            go.transform.position = Vector3.zero;
            m_qui = m_fatti[i] = new Pezzo { go = go, mesh = new MeshBatcher(go.transform, "Confine", false), padrone = SalentoWorld.Hash("confine " + i) };
            int prima = PropInstancer.Owner;
            PropInstancer.Owner = m_qui.padrone;      // piante e pannelli se ne vanno col loro tratto
            try
            {
                var rng = new System.Random(t.id * 7919 + 3);
                if (t.varco == null) Riempi(t, 0f, t.lungo, rng);
                else
                {
                    Riempi(t, 0f, t.varco.t - t.varco.mezza, rng);
                    Riempi(t, t.varco.t + t.varco.mezza, t.lungo, rng);
                    Cantiere(t, rng);
                }
                if (t.tipo == Tipo.Solare) Pannelli(t);
                m_qui.mesh.Flush();
            }
            finally { PropInstancer.Owner = prima; }
        }

        /// <summary>Il tratto da t0 a t1, tolto quello che sta in mare (la rete entra in acqua di qualche metro).</summary>
        void Riempi(Tratto t, float t0, float t1, System.Random rng)
        {
            if (t1 - t0 < 1f) return;
            int n = Mathf.Max(1, Mathf.CeilToInt((t1 - t0) / 4f)), inizio = -1;
            float passo = (t1 - t0) / n;
            for (int k = 0; k <= n + 1; k++)
            {
                bool buono = false;
                for (int s = -1; s <= 1 && k <= n && !buono; s++) buono = m_world.IsOnLand(Su(t.a + t.d * (t0 + passo * k + s * 8f)));
                if (buono) { if (inizio < 0) inizio = k; continue; }
                if (inizio >= 0 && k - 1 > inizio) Fila(t, t0 + passo * inizio, t0 + passo * (k - 1), rng);
                inizio = -1;
            }
        }

        void Fila(Tratto t, float t0, float t1, System.Random rng)
        {
            Vector3 d = Su(t.d), n = Su(t.n);
            float R() => (float)rng.NextDouble();
            float versoFuori = Mathf.Atan2(n.x, n.z) * Mathf.Rad2Deg, yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, len = t1 - t0;
            Vector3 P(float s, float q) => Su(t.a) + d * s + n * q;

            // l'urto: ferma chi salta e regge un'auto lanciata
            float dove = t.tipo == Tipo.Canale ? 0.55f : 0f;
            int urti = Mathf.Max(1, Mathf.RoundToInt(len / 12f));
            for (int k = 0; k < urti; k++) Urto(P(t0 + len * k / urti, dove), P(t0 + len * (k + 1) / urti, dove));

            int pezzi = Mathf.Max(1, Mathf.RoundToInt(len / 6f));
            float l = len / pezzi;
            switch (t.tipo)
            {
                case Tipo.MuroSecco:
                    var pietra = m_qui.mesh.Get(m_mats.PietraSeccaDi(P(t0, 0f)));
                    for (int k = 0; k < pezzi; k++)
                        pietra.AddWall(P(t0 + l * (k + 0.5f), 0f) + Vector3.down * 0.15f, l + 0.1f, yaw, 0.95f, 0.6f, 2.15f + R() * 0.14f);
                    FichiDIndia(P, t0, t1, 1.7f, rng);
                    break;
                case Tipo.MuroTufo: Masseria(P, d, t0, t1, yaw, rng); break;
                case Tipo.Canale: Canale(P, t0, t1, yaw, rng); break;
                default: Rete(P, t0, t1, yaw, t.tipo == Tipo.Solare); break;
            }

            // le targhe, una ogni quaranta metri, dalla parte di chi arriva
            string targa = t.tipo == Tipo.Solare ? "cfn_targa_solare" : t.tipo == Tipo.Canale ? "cfn_targa_canale" : "cfn_targa_privata";
            float filo = t.tipo == Tipo.Canale ? 0.44f : t.tipo == Tipo.MuroSecco ? -0.42f : t.tipo == Tipo.MuroTufo ? -0.18f : -0.05f;
            for (float s = t0 + 8f + R() * 18f; s < t1 - 2f; s += 34f + R() * 16f)
                m_lib.Add(targa, m_qui.mesh, m_qui.mesh, P(s, filo) + Vector3.up * Fondo(P(s, filo)), versoFuori, 1f, fondi: true);
        }

        static Vector3 Su(Vector2 p) => new Vector3(p.x, 0f, p.y);

        /// <summary>Quanto sta sotto il terreno il suolo vero: sulla spiaggia la sabbia, in mare il fondale.</summary>
        float Fondo(Vector3 p)
        {
            if (Spiagge.Leggi(p.x, p.z, out var sabbia)) return Mathf.Min(0f, sabbia.y - Rilievo.Quota(p));
            return m_world.IsOnLand(p) ? 0f : -2.5f - Rilievo.Quota(p);
        }

        void Urto(Vector3 a, Vector3 b)
        {
            float qa = Rilievo.Quota(a) + Fondo(a), qb = Rilievo.Quota(b) + Fondo(b);
            Vector3 c = (a + b) * 0.5f, v = b - a;
            Scatola(new Vector3(c.x, Mathf.Min(qa, qb) + 1.6f + Mathf.Abs(qa - qb) * 0.5f, c.z), Quaternion.Euler(0f, Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg, 0f),
                new Vector3(0.35f, 4f + Mathf.Abs(qa - qb), v.magnitude + 0.2f));
        }

        void Scatola(Vector3 centro, Quaternion giro, Vector3 lati)
        {
            var go = new GameObject("Urto");
            go.transform.SetParent(m_qui.go.transform, false);
            go.transform.SetPositionAndRotation(centro, giro);
            go.AddComponent<BoxCollider>().size = lati;
        }

        delegate Vector3 Punto(float lungo, float fuori);

        /// <summary>Rete zincata coi paletti; attorno ai pannelli è più alta, col filo spinato.</summary>
        void Rete(Punto P, float t0, float t1, float yaw, bool alta)
        {
            var maglia = m_qui.mesh.Get(m_mats.Rete);
            var ferro = m_qui.mesh.Get(m_mats.Zincato);
            float h = alta ? 2.4f : 2f;
            int fili = alta ? 3 : 1, n = Mathf.Max(1, Mathf.RoundToInt((t1 - t0) / 3f));
            float l = (t1 - t0) / n;
            for (int k = 0; k <= n; k++)
            {
                Vector3 a = P(t0 + l * k, 0f);
                a.y = Fondo(a);
                ferro.AddBox(a + Vector3.down * 0.3f, new Vector3(0.06f, h + 0.35f + (alta ? 0.42f : 0.12f), 0.06f), yaw);
                if (k == n) break;
                Vector3 b = P(t0 + l * (k + 1), 0f);
                b.y = Fondo(b);
                Vector3 su = Vector3.up * h;
                float u = l * 2f;
                maglia.QuadUV(a, a + su, b + su, b, 0f, u, 0f, h * 2f);
                maglia.QuadUV(b, b + su, a + su, a, u, 0f, 0f, h * 2f);
                Filo(ferro, a + su, b + su, 0.022f);
                for (int i = 1; i <= fili; i++) Filo(ferro, a + su + Vector3.up * (i * 0.13f), b + su + Vector3.up * (i * 0.13f), 0.011f);
            }
        }

        /// <summary>Un filo teso fra due punti, in piano: due strisce incrociate, che bastano a qualunque distanza.</summary>
        static void Filo(MeshBuilder m, Vector3 a, Vector3 b, float mezzo)
        {
            Vector3 lato = Vector3.Cross(b - a, Vector3.up).normalized, su = Vector3.up * mezzo;
            m.AddQuad(a - su, a + su, b + su, b - su);
            m.AddQuad(b - su, b + su, a + su, a - su);
            lato *= mezzo;
            m.AddQuad(a - lato, a + lato, b + lato, b - lato);
            m.AddQuad(b - lato, b + lato, a + lato, a - lato);
        }

        /// <summary>Muro di cinta in conci di tufo coi pilastrini; uno su due ha un cancello, chiuso.</summary>
        void Masseria(Punto P, Vector3 d, float t0, float t1, float yaw, System.Random rng)
        {
            const float Alto = 2.25f, Luce = 3.6f;
            var tufo = m_qui.mesh.Get(m_mats.Tufo);
            var cima = m_qui.mesh.Get(m_mats.PietraLeccese);
            void Muro(float da, float a)
            {
                if (a - da < 0.5f) return;
                int n = Mathf.Max(1, Mathf.RoundToInt((a - da) / 4.5f));
                float l = (a - da) / n;
                for (int k = 0; k <= n; k++)
                {
                    Vector3 p = P(da + l * k, 0f);
                    tufo.AddBox(p + Vector3.down * 0.3f, new Vector3(0.46f, Alto + 0.6f, 0.46f), yaw);
                    cima.AddBox(p + Vector3.up * (Alto + 0.3f), new Vector3(0.58f, 0.1f, 0.58f), yaw, true);
                    if (k == n) break;
                    Vector3 c = P(da + l * (k + 0.5f), 0f);
                    tufo.AddWall(c + Vector3.down * 0.3f, l + 0.05f, yaw, 0.32f, 0.3f, Alto + 0.3f, 2f);
                    cima.AddBox(c + Vector3.up * Alto, new Vector3(0.44f, 0.08f, l + 0.05f), yaw, true);
                }
            }
            if (t1 - t0 < 40f || rng.NextDouble() < 0.4) { Muro(t0, t1); return; }
            float s = Mathf.Lerp(t0 + 12f, t1 - 12f, (float)rng.NextDouble());
            Muro(t0, s - Luce * 0.5f - 0.35f);
            Muro(s + Luce * 0.5f + 0.35f, t1);
            for (int lato = -1; lato <= 1; lato += 2)
            {
                Vector3 p = P(s + lato * (Luce * 0.5f + 0.35f), 0f);
                tufo.AddBox(p + Vector3.down * 0.3f, new Vector3(0.7f, 3.3f, 0.7f), yaw);
                cima.AddBox(p + Vector3.up * 3f, new Vector3(0.9f, 0.14f, 0.9f), yaw, true);
                cima.AddCylinder(p + Vector3.up * 3.14f, 0.3f, 0.5f, 8, 0.02f);
            }
            OsmTownBuilder.Cancellata(m_qui.mesh.Get(m_mats.Cancellata), m_qui.mesh.Get(m_mats.Ferro), P(s, 0f), d, Luce, 2.4f);
        }

        /// <summary>Canale di bonifica fra due argini di terra: una spalletta di cemento, l'acqua e le canne sulle due sponde.</summary>
        void Canale(Punto P, float t0, float t1, float yaw, System.Random rng)
        {
            float R() => (float)rng.NextDouble();
            var terra = m_qui.mesh.Get(m_mats.Scarpata);
            var cemento = m_qui.mesh.Get(m_mats.Cemento);
            var acqua = m_qui.mesh.Get(Laghi.Acqua(m_mats));
            Vector2[][] argini =
            {
                new[] { new Vector2(-1.5f, -0.1f), new Vector2(0.1f, 1.05f), new Vector2(1f, 1.05f), new Vector2(2.4f, 0.1f) },
                new[] { new Vector2(6.6f, 0.1f), new Vector2(8f, 1.05f), new Vector2(8.9f, 1.05f), new Vector2(10.5f, -0.1f) },
            };
            int n = Mathf.Max(1, Mathf.RoundToInt((t1 - t0) / 6f));
            float l = (t1 - t0) / n;
            Vector3 V(float s, Vector2 q) => P(s, q.x) + Vector3.up * q.y;
            for (int k = 0; k < n; k++)
            {
                float s0 = t0 + l * k, s1 = s0 + l;
                foreach (var a in argini)
                    for (int j = 0; j + 1 < a.Length; j++)      // nella texture c'è l'altezza da terra: ci fa crescere l'erba
                        Viadotti.Faccia(terra, V(s0, a[j]), V(s1, a[j]), V(s1, a[j + 1]), V(s0, a[j + 1]),
                            new Vector2(a[j].y, 0f), new Vector2(a[j].y, 0f), new Vector2(a[j + 1].y, 0f), new Vector2(a[j + 1].y, 0f), Vector3.up);
                Superstrada.Faccia(acqua, V(s0, new Vector2(1.5f, 0.6f)), V(s1, new Vector2(1.5f, 0.6f)), V(s1, new Vector2(7.5f, 0.6f)), V(s0, new Vector2(7.5f, 0.6f)), Vector3.up);
                cemento.AddBox(P((s0 + s1) * 0.5f, 0.55f) + Vector3.up * 0.8f, new Vector3(0.18f, 1.3f, l + 0.02f), yaw);
            }
            // ai due capi il canale finisce contro una chiusa, e gli argini con un muretto
            foreach (float s in new[] { t0, t1 })
                cemento.AddBox(P(s, 4.5f) + Vector3.down * 0.2f, new Vector3(10.4f, 1.55f, 0.35f), yaw);
            for (float s = t0 + 0.8f; s < t1 - 0.6f; s += 1.15f)
                for (int fila = 0; fila < 3; fila++)
                {
                    if (R() < (fila == 0 ? 0.75f : 0.12f)) continue;      // dalla parte di chi guarda poche, se no l'acqua non si vede
                    float q = fila == 0 ? 2.6f : fila == 1 ? 7.3f : 8.5f;
                    m_lib.AddInstanced(R() < 0.5f ? "canne_1" : "canne_2", P(s + (R() - 0.5f) * 0.8f, q + (R() - 0.5f) * 0.4f) + Vector3.up * (fila == 0 ? 0f : fila == 1 ? 0.6f : 0.95f),
                        R() * 360f, Vector3.one * (0.8f + R() * 0.35f), 420f, fila == 0);
                }
        }

        void FichiDIndia(Punto P, float t0, float t1, float fuori, System.Random rng)
        {
            float R() => (float)rng.NextDouble();
            for (float s = t0 + 2f; s < t1 - 1f; s += 3f + R() * 5f)
                if (R() < 0.6f) m_lib.AddInstanced("fico_india_" + (1 + rng.Next(3)), P(s, fuori + R() * 1.2f), R() * 360f, Vector3.one * (1.2f + R() * 0.7f), 480f);
        }

        /// <summary>I pannelli dietro la rete, in file verso sud comunque giri il confine, con le corsie; e la cabina elettrica.</summary>
        void Pannelli(Tratto t)
        {
            float cabina = t.lungo * (0.2f + 0.6f * Caso(t.id, 3));
            Vector3 v = Su(t.a + t.d * cabina + t.n * 4.2f);
            float giro = Mathf.Atan2(t.n.x, t.n.y) * Mathf.Rad2Deg;
            m_lib.Add("cfn_cabina", m_qui.mesh, m_qui.mesh, v, giro, 1f, fondi: true);

            Vector2 a = t.a + t.n * DalConfine, b = t.b + t.n * DalConfine, c = a + t.n * t.fondo, e = b + t.n * t.fondo;
            Vector2 min = Vector2.Min(Vector2.Min(a, b), Vector2.Min(c, e)), max = Vector2.Max(Vector2.Max(a, b), Vector2.Max(c, e));
            // la griglia è la stessa per tutta la mappa: due campi vicini hanno le file allineate
            for (int iz = Mathf.CeilToInt(min.y / 6.5f); iz * 6.5f < max.y; iz++)
                for (int ix = Mathf.CeilToInt(min.x / 10.2f); ix * 10.2f < max.x; ix++)
                {
                    if (((ix % 7) + 7) % 7 == 0) continue;
                    var m = new Vector2(ix * 10.2f, iz * 6.5f);
                    bool dentro = true;
                    for (int i = 0; i < 4 && dentro; i++)
                    {
                        Vector2 p = m + new Vector2(i % 2 * 10f - 5f, i / 2 * 3f - 1.5f), w = p - a;
                        float lungo = Vector2.Dot(w, t.d), fuori = Vector2.Dot(w, t.n);
                        dentro = lungo > 3f && lungo < t.lungo - 3f && fuori > 0f && fuori < t.fondo && m_world.IsOnLand(Su(p));
                        if (dentro && t.id > 0 && s_tratti[t.id - 1].tipo == Tipo.Solare) dentro = !Copre(s_tratti[t.id - 1], p, 1f);     // all'interno di una curva i campi si toccano
                    }
                    if (!dentro) continue;
                    Vector3 o = Su(m), da = Rilievo.A(o - Vector3.right * 5f), al = Rilievo.A(o + Vector3.right * 5f);
                    if (Mathf.Abs(da.y - al.y) > 1.5f) continue;
                    o.y = (da.y + al.y) * 0.5f - Rilievo.Quota(o);
                    m_lib.AddInstanced("pannelli_solari", Matrix4x4.TRS(o, Quaternion.Euler(0f, 0f, Mathf.Atan2(al.y - da.y, 10f) * Mathf.Rad2Deg), Vector3.one), 640f, true);
                }
        }

        // ------------------------------------------------------------------ i lavori in corso

        /// <summary>La strada continua, ma non ci si passa: cartellone, blocchi di cemento, transenne e recinzione; dietro, il
        /// cantiere abbandonato con l'erba che è cresciuta sull'asfalto.</summary>
        void Cantiere(Tratto t, System.Random rng)
        {
            var v = t.varco;
            float R() => (float)rng.NextDouble();
            bool binario = v.strada.kind == "ferrovia";
            float yaw = Mathf.Atan2(v.dir.x, v.dir.y) * Mathf.Rad2Deg, mezza = v.larga * 0.5f;
            Vector3 z = Su(v.dir), x = new Vector3(z.z, 0f, -z.x);      // z = fuori dalla mappa, x = a destra di chi arriva
            Vector3 P(float destra, float avanti) => Su(v.p) + x * destra + z * avanti;

            // la recinzione, sul filo delle reti
            float lungo = 2f * v.mezza;
            int n = Mathf.Max(1, Mathf.CeilToInt(lungo / 3.4f));
            float filo = Mathf.Atan2(t.n.x, t.n.y) * Mathf.Rad2Deg;
            for (int k = 0; k < n; k++)
                Posa("cfn_pannello", Su(t.a + t.d * (v.t - v.mezza + lungo * (k + 0.5f) / n) + t.n * (k % 2 * 0.1f)), filo + (R() - 0.5f) * 5f);
            Urto(Su(t.a + t.d * (v.t - v.mezza - 0.2f)), Su(t.a + t.d * (v.t + v.mezza + 0.2f)));
            if (binario) { LineaInterrotta(P, yaw, rng); return; }

            // davanti: transenne, poi i blocchi di cemento per tutta la larghezza
            int file = Mathf.Max(1, Mathf.RoundToInt(v.larga / 2.6f));
            for (int k = 0; k < file; k++)
                Posa(k == file / 2 ? "cfn_chiusa" : "cfn_transenna", P((k - (file - 1) * 0.5f) * 2.6f, -4f + (R() - 0.5f) * 0.5f), yaw + (R() - 0.5f) * 14f);
            int blocchi = Mathf.CeilToInt((v.larga + 1f) / 3.1f);
            for (int k = 0; k < blocchi; k++)
                Posa("aer_jersey", P((k - (blocchi - 1) * 0.5f) * 3.1f, -8f + (R() - 0.5f) * 0.3f), yaw + (R() - 0.5f) * 5f);
            Posa("cfn_cartellone", P(mezza + 2.1f, -13f), yaw - 9f);

            // dietro: il cantiere
            Posa("cfn_ghiaia", P(-mezza * 0.45f, 8f), yaw + 20f);
            Posa("cfn_tubi", P(mezza + 1.2f, 9f), yaw + 8f);
            Posa("cfn_baracca", P(-mezza - 4.2f, 15f), yaw + 14f);
            Posa("cfn_transenna", P(mezza * 0.4f, 15f), yaw + 38f);
            Posa("cfn_ghiaia", P(mezza * 0.5f, 24f), yaw + 100f);
            for (int k = 0; k < 90; k++)
            {
                float avanti = 1.5f + 75f * R() * R(), destra = (R() * 2f - 1f) * (mezza + 1f);
                m_lib.AddInstanced(R() < 0.35f ? "erba_fiorita" : "erba_secca", P(destra, avanti), R() * 360f, Vector3.one * (0.35f + R() * 0.6f), 160f, false);
            }
        }

        /// <summary>I binari proseguono, ma il treno no: un tronchino messo di traverso alla linea e, dietro la recinzione, i mucchi
        /// di pietrisco mai stesi e l'erba fra le traversine. P: x = a destra, y = avanti, dal punto dove i binari tagliano il confine.</summary>
        void LineaInterrotta(Punto P, float yaw, System.Random rng)
        {
            float R() => (float)rng.NextDouble();
            Vector3 fine = P(0f, -5f);
            Ferrovia.Paraurti(m_qui.mesh, m_mats, fine, yaw);
            Scatola(Rilievo.Su(P(0f, -6.6f) + Vector3.up * 0.65f), Quaternion.Euler(0f, yaw, 0f), new Vector3(2.5f, 1.3f, 0.5f));
            Posa("cfn_transenna", P(-3.1f, -5.6f), yaw - 12f);
            Posa("cfn_ghiaia", P(4.2f, 7f), yaw + 25f);
            Posa("cfn_ghiaia", P(-0.4f, 13f), yaw + 80f);
            Posa("cfn_baracca", P(-7f, 17f), yaw + 8f);
            for (int k = 0; k < 90; k++)
            {
                float avanti = 1.2f + 75f * R() * R(), destra = (R() * 2f - 1f) * 2.6f;
                m_lib.AddInstanced(R() < 0.35f ? "erba_fiorita" : "erba_secca", P(destra, avanti), R() * 360f, Vector3.one * (0.35f + R() * 0.5f), 160f, false);
            }
        }

        /// <summary>Un pezzo del cantiere con le sue scatole di collisione.</summary>
        void Posa(string nome, Vector3 p, float yaw)
        {
            m_lib.Add(nome, m_qui.mesh, m_qui.mesh, p, yaw, 1f, fondi: true);
            var b = m_lib.Scatole(nome);
            var giro = Quaternion.Euler(0f, yaw, 0f);
            for (int i = 0; b != null && i + 5 < b.Count; i += 6)
                Scatola(Rilievo.Su(p + giro * new Vector3(b[i], b[i + 1], b[i + 2])), giro, new Vector3(b[i + 3], b[i + 4], b[i + 5]));
        }
    }
}
