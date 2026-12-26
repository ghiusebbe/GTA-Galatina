using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// I muretti a secco sui confini dei campi (Campi.Muri): in tutta la mappa sarebbero migliaia di chilometri, quindi
    /// esistono solo attorno alla camera. Zone da 96 m create e buttate mentre ci si sposta, sempre uguali (il caso
    /// dipende dal pezzo di muro): nuclei con la collisione fino a 200 m, pietre in instancing fino a Muretto.Vista.
    /// Più lontano resta la riga dipinta dallo shader del terreno negli stessi punti.
    /// </summary>
    public class MurettiCampi : MonoBehaviour
    {
        const float Zona = 96f;
        const int Raggio = 2;          // zone attorno alla camera (2 = almeno 190 m)
        const float Strada = 6f;       // dal bordo dell'asfalto e dai binari
        const float Luogo = 75f;       // attorno ai luoghi fuori paese: lì si gioca (i punti delle missioni arrivano a 58 m), niente muri

        class Pezzo { public Mesh mesh; public Material mat; public readonly List<Matrix4x4> m = new List<Matrix4x4>(); }
        class Blocco
        {
            public GameObject go; public MeshBatcher nuclei; public Bounds bounds; public bool pieno;
            public readonly List<(Pezzo pezzo, Matrix4x4 m)> pietre = new List<(Pezzo, Matrix4x4)>();
        }

        SalentoWorld m_world;
        SalentoMaterials m_mats;
        PropLibrary m_lib;
        Campi m_campi;
        readonly List<(Vector2 p, float r)> m_liberi = new List<(Vector2, float)>();
        readonly HashSet<Vector2Int> m_contrade = new HashSet<Vector2Int>();       // già divise in zone
        readonly Dictionary<Vector2Int, List<Campi.Muro>> m_muri = new Dictionary<Vector2Int, List<Campi.Muro>>();
        readonly Dictionary<Vector2Int, Blocco> m_blocchi = new Dictionary<Vector2Int, Blocco>();
        readonly Dictionary<(string, int), Pezzo> m_pezzi = new Dictionary<(string, int), Pezzo>();
        readonly List<Vector2Int> m_via = new List<Vector2Int>();
        readonly Plane[] m_piani = new Plane[6];

        static Vector2Int ZonaDi(Vector2 p) => new Vector2Int(Mathf.FloorToInt(p.x / Zona), Mathf.FloorToInt(p.y / Zona));

        public void Init(SalentoWorld world, SalentoMaterials mats, Campi campi)
        {
            m_world = world; m_mats = mats; m_campi = campi;
            m_lib = OsmTownBuilder.Lib(mats);
            foreach (var poi in world.Data.pois)
            {
                if (!world.TryGetPoi(poi.id, out var c, out _)) continue;
                var p = new Vector2(c.x, c.z);
                if (!world.IsInsideAnyTown(p)) m_liberi.Add((p, Luogo + poi.clearRadius));
            }
        }

        void Update()
        {
            var cam = Camera.main;
            if (cam == null || m_world == null || !m_world.IsBuilt) return;
            Vector3 cp = cam.transform.position;
            var qui = ZonaDi(new Vector2(cp.x, cp.z));

            m_via.Clear();
            foreach (var k in m_blocchi.Keys)
                if (Mathf.Abs(k.x - qui.x) > Raggio + 1 || Mathf.Abs(k.y - qui.y) > Raggio + 1) m_via.Add(k);
            foreach (var k in m_via) { Butta(m_blocchi[k]); m_blocchi.Remove(k); }

            Crea(qui);

            GeometryUtility.CalculateFrustumPlanes(cam, m_piani);
            const float VistaSq = Muretto.Vista * Muretto.Vista;
            foreach (var p in m_pezzi.Values) p.m.Clear();
            foreach (var b in m_blocchi.Values)
            {
                if (!b.pieno || b.bounds.SqrDistance(cp) > VistaSq || !GeometryUtility.TestPlanesAABB(m_piani, b.bounds)) continue;
                foreach (var (pezzo, m) in b.pietre)
                {
                    float dx = m.m03 - cp.x, dy = m.m13 - cp.y, dz = m.m23 - cp.z;
                    if (dx * dx + dy * dy + dz * dz < VistaSq) pezzo.m.Add(m);
                }
            }
            foreach (var p in m_pezzi.Values)
            {
                if (p.m.Count == 0) continue;
                var rp = new RenderParams(p.mat)
                {
                    worldBounds = new Bounds(cp, Vector3.one * (Muretto.Vista * 2f + 10f)),
                    shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off,   // l'ombra la fa il nucleo
                    receiveShadows = true,
                };
                for (int s = 0; s < p.m.Count; s += 1023)
                    Graphics.RenderMeshInstanced(rp, p.mesh, 0, p.m, Mathf.Min(1023, p.m.Count - s), s);
            }
        }

        /// <summary>Una zona nuova per fotogramma, dalla più vicina.</summary>
        void Crea(Vector2Int qui)
        {
            for (int r = 0; r <= Raggio; r++)
                for (int dz = -r; dz <= r; dz++)
                    for (int dx = -r; dx <= r; dx++)
                    {
                        if (Mathf.Max(Mathf.Abs(dx), Mathf.Abs(dz)) != r) continue;
                        var k = new Vector2Int(qui.x + dx, qui.y + dz);
                        if (m_blocchi.ContainsKey(k)) continue;
                        m_blocchi[k] = Riempi(k);
                        return;
                    }
        }

        static void Butta(Blocco b)
        {
            if (b.nuclei != null) foreach (var mesh in b.nuclei.Meshes) SalentoWorld.SafeDestroy(mesh);
            if (b.go != null) SalentoWorld.SafeDestroy(b.go);
        }

        Blocco Riempi(Vector2Int k)
        {
            var b = new Blocco();
            // i muri delle contrade che possono arrivare fin qui, divisi una volta per tutte fra le zone (dal loro punto di mezzo)
            var contrada = Campi.ContradaDi(new Vector2((k.x + 0.5f) * Zona, (k.y + 0.5f) * Zona));
            for (int dz = -2; dz <= 2; dz++)
            for (int dx = -2; dx <= 2; dx++)
            {
                var c = new Vector2Int(contrada.x + dx, contrada.y + dz);
                if (!m_contrade.Add(c)) continue;
                var lista = new List<Campi.Muro>();
                m_campi.Muri(c.x, c.y, lista);
                foreach (var muro in lista)
                {
                    var z = ZonaDi((muro.a + muro.b) * 0.5f);
                    if (!m_muri.TryGetValue(z, out var l)) m_muri[z] = l = new List<Campi.Muro>();
                    l.Add(muro);
                }
            }
            if (!m_muri.TryGetValue(k, out var muri)) return b;

            b.go = new GameObject($"Muretti dei campi {k.x} {k.y}");
            b.go.transform.SetParent(transform, false);
            b.nuclei = new MeshBatcher(b.go.transform, "Muretto", true) { Subito = true };
            foreach (var muro in muri) Posa(b, muro);
            b.nuclei.Flush();
            return b;
        }

        /// <summary>Il pezzo di muro, tolti i tratti dove non ci può stare (strade, paesi, luoghi, mare, boschi).</summary>
        void Posa(Blocco b, Campi.Muro muro)
        {
            const float Passo = 4f;
            float len = (muro.b - muro.a).magnitude;
            Vector2 mid = (muro.a + muro.b) * 0.5f, dir = (muro.b - muro.a) / len;
            // controlli costosi una volta per pezzo: punto per punto solo dove servono
            float mezzo = len * 0.5f;
            bool strada = m_world.DistanceToNearestRoad(mid, out _) < Strada + mezzo, paese = m_world.IsInsideAnyTown(mid, 30f + mezzo);
            bool luogo = m_world.LuogoVicino(mid, 4f + mezzo);

            var stile = new Muretto.Stile(new System.Random(muro.linea), muro.tinta);
            var rng = new System.Random(muro.linea * 31 + Mathf.RoundToInt(muro.a.x * 7f) + Mathf.RoundToInt(muro.a.y * 13f));
            int n = Mathf.Max(1, Mathf.CeilToInt(len / Passo));
            int inizio = -1;    // primo punto buono del tratto in corso
            for (int i = 0; i <= n + 1; i++)
            {
                bool buono = i <= n && Libero(muro.a + dir * (len * i / n), strada, paese, luogo);
                if (buono) { if (inizio < 0) inizio = i; continue; }
                if (inizio < 0) continue;
                int fine = i - 1;
                if (fine > inizio)
                {
                    bool capoA = inizio == 0 && !muro.testaA, capoB = fine == n && !muro.testaB;   // continua nel pezzo accanto
                    if (inizio == 0) stile.giunto = muro.giuntoA;
                    Vector2 p = muro.a + dir * (len * inizio / n), q = muro.a + dir * (len * fine / n);
                    Muretto.Tratto(b.nuclei, m_mats, new Vector3(p.x, 0, p.y), new Vector3(q.x, 0, q.y), rng, stile, !capoA, !capoB,
                        capoB ? muro.giuntoB : '\0', (nome, m) => Pietra(b, nome, m, stile.tinta));
                }
                inizio = -1;
            }
        }

        bool Libero(Vector2 p, bool strada, bool paese, bool luogo)
        {
            int suolo = Suolo.Classe(p.x, p.y);
            if (suolo != Suolo.Coltura && suolo != Suolo.Terra && suolo != Suolo.Incolto || Confine.Occupato(p, 0.5f)) return false;
            foreach (var l in m_liberi) if ((l.p - p).sqrMagnitude < l.r * l.r) return false;
            var p3 = new Vector3(p.x, 0, p.y);
            return !(paese && m_world.IsInsideAnyTown(p, 30f)) && !(luogo && m_world.IsInsidePoiClearance(p, 4f))
                && !(strada && m_world.DistanceToNearestRoad(p, out _) < Strada) && m_world.IsOnLand(p3) && Rilievo.Quota(p3) > 1.5f;
        }

        void Pietra(Blocco b, string nome, Matrix4x4 m, int tinta)
        {
            if (!m_pezzi.TryGetValue((nome, tinta), out var pezzo))
            {
                pezzo = new Pezzo { mesh = m_lib.Forma(nome), mat = Muretto.Materiale(m_mats, tinta) };
                pezzo.mat.enableInstancing = true;
                m_pezzi[(nome, tinta)] = pezzo;
            }
            if (pezzo.mesh == null) return;
            m.m13 += Rilievo.Quota(m.m03, m.m23);
            b.pietre.Add((pezzo, m));
            var ingombro = new Bounds(m.GetColumn(3), new Vector3(3f, 4f, 3f));
            if (b.pieno) b.bounds.Encapsulate(ingombro); else { b.bounds = ingombro; b.pieno = true; }
        }
    }
}
