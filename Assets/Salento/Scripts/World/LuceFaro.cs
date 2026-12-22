using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La luce di un faro, di notte (campo "faro" del luogo in world.json): i fasci che girano e il bagliore della lanterna, che lampeggia
    /// quando un fascio passa sulla telecamera. I porti hanno luci fisse, che si accendono e si spengono senza fasci ("acceso").
    /// Disegna tutto lo shader Salento/LuceFaro in una mesh sola, senza luci vere: il fascio corre in alto e a terra non illuminerebbe niente.
    /// </summary>
    public class LuceFaro : MonoBehaviour
    {
        const float Portata = 4000f;      // oltre, il bagliore è già spento nello shader
        const float Lampo = 0.28f;        // secondi: il lampo dura circa mezzo secondo
        const int Tratti = 10;            // pezzi di ogni fascio: si aprono verso la telecamera nello shader

        static readonly int s_idLampo = Shader.PropertyToID("_Lampo");
        static readonly int s_idAcceso = Shader.PropertyToID("_Acceso");
        static readonly int s_idLampade = Shader.PropertyToID("_SalentoLampade");
        static Material s_mat;

        Renderer m_disegno;
        MaterialPropertyBlock m_valori;
        Mesh m_mesh;
        FaroData m_dati;
        float[] m_fasci;                  // gradi di ogni fascio attorno alla verticale; vuoto = luce fissa
        float m_giro;                     // secondi per un giro
        float m_prossimo;
        bool m_libera;

        /// <summary>Mette la luce in cima al modello di un faro.</summary>
        public static void Crea(Transform modello, FaroData dati)
        {
            if (s_mat == null)
            {
                var sh = Resources.Load<Shader>("Salento/LuceFaro");
                if (sh == null) return;
                s_mat = new Material(sh);
            }
            var go = new GameObject("Luce del faro");
            go.transform.SetParent(modello, false);
            go.transform.localPosition = dati.luce;
            var f = go.AddComponent<LuceFaro>();
            f.m_dati = dati;
            if (dati.acceso > 0f) f.m_fasci = new float[0];
            else if (dati.lampi <= 1)
            {
                f.m_fasci = new[] { 0f, 180f };                  // due fasci opposti: un giro ogni due lampi
                f.m_giro = dati.periodo * 2f;
            }
            else
            {
                f.m_fasci = new float[dati.lampi];               // un gruppo di fasci vicini, poi il buio
                for (int i = 0; i < dati.lampi; i++) f.m_fasci[i] = i * 360f / (dati.lampi * 2f);
                f.m_giro = dati.periodo;
            }
            f.m_mesh = Forma(f.m_fasci);
            f.m_valori = new MaterialPropertyBlock();
            go.AddComponent<MeshFilter>().sharedMesh = f.m_mesh;
            f.m_disegno = go.AddComponent<MeshRenderer>();
            f.m_disegno.sharedMaterial = s_mat;
            f.m_disegno.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            f.m_disegno.receiveShadows = false;
            f.m_disegno.enabled = false;
        }

        /// <summary>Vertici che lo shader apre verso la telecamera. Fascio: x = 0, y = lato (-1/1), z = quanto lontano (0..1), uv = direzione.
        /// Bagliore: x = 1, y e z = angolo del quadrato.</summary>
        static Mesh Forma(float[] fasci)
        {
            int nv = fasci.Length * (Tratti + 1) * 2 + 4;
            var v = new Vector3[nv];
            var uv = new Vector2[nv];
            var t = new int[fasci.Length * Tratti * 6 + 6];
            int k = 0, q = 0;
            foreach (float gradi in fasci)
            {
                var dir = new Vector2(Mathf.Sin(gradi * Mathf.Deg2Rad), Mathf.Cos(gradi * Mathf.Deg2Rad));
                for (int i = 0; i <= Tratti; i++)
                {
                    v[k] = new Vector3(0f, -1f, i / (float)Tratti);
                    v[k + 1] = new Vector3(0f, 1f, i / (float)Tratti);
                    uv[k] = uv[k + 1] = dir;
                    if (i < Tratti)
                    {
                        t[q++] = k; t[q++] = k + 1; t[q++] = k + 3;
                        t[q++] = k; t[q++] = k + 3; t[q++] = k + 2;
                    }
                    k += 2;
                }
            }
            v[k] = new Vector3(1f, -1f, -1f); v[k + 1] = new Vector3(1f, 1f, -1f);
            v[k + 2] = new Vector3(1f, 1f, 1f); v[k + 3] = new Vector3(1f, -1f, 1f);
            t[q++] = k; t[q++] = k + 1; t[q++] = k + 2;
            t[q++] = k; t[q++] = k + 2; t[q++] = k + 3;
            var m = new Mesh { name = "Luce del faro" };
            m.vertices = v; m.uv = uv; m.triangles = t;
            m.bounds = new Bounds(Vector3.zero, Vector3.one * (Portata * 2f));   // il bagliore si vede oltre la distanza di disegno: non va scartato
            return m;
        }

        void OnDestroy() { if (m_mesh != null) Destroy(m_mesh); }

        void Update()
        {
            var cam = Camera.main;
            // stessa accensione dei lampioni, dal tramonto all'alba (Lampioni.cs)
            if (cam == null || Shader.GetGlobalFloat(s_idLampade) <= 0f)
            {
                m_disegno.enabled = false;
                return;
            }
            Vector3 occhio = cam.transform.position;
            if (Time.time >= m_prossimo)
            {
                m_prossimo = Time.time + 0.3f;
                m_libera = Libera(occhio);
            }
            m_disegno.enabled = m_libera;
            if (!m_libera) return;

            float lampo = 0f, acceso = 1f;
            if (m_fasci.Length == 0)
            {
                float t = Mathf.Repeat(Time.time, m_dati.periodo);
                acceso = Mathf.Clamp01(Mathf.Min(t, m_dati.acceso - t) / 0.12f);
                lampo = 0.5f * acceso;
            }
            else
            {
                float giro = Mathf.Repeat(Time.time / m_giro, 1f) * 360f;
                transform.rotation = Quaternion.Euler(0f, giro, 0f);
                Vector3 d = occhio - transform.position;
                float verso = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
                foreach (float gradi in m_fasci)
                {
                    float s = Mathf.DeltaAngle(giro + gradi, verso) / 360f * m_giro / Lampo;   // quanto manca al passaggio del fascio
                    lampo = Mathf.Max(lampo, Mathf.Exp(-s * s));
                }
            }
            m_valori.SetFloat(s_idLampo, lampo);
            m_valori.SetFloat(s_idAcceso, acceso);
            m_disegno.SetPropertyBlock(m_valori);
        }

        /// <summary>La lanterna si vede dalla telecamera? Vicino ci pensa la profondità; da lontano le colline non sono disegnate,
        /// quindi si guarda il rilievo lungo la linea di vista.</summary>
        bool Libera(Vector3 da)
        {
            Vector3 a = transform.position;
            float d = Vector3.Distance(da, a);
            if (d > Portata) return false;
            const float Vicino = 250f, Passo = 40f;
            for (float s = Vicino; s < d - Passo; s += Passo)
            {
                Vector3 p = Vector3.Lerp(da, a, s / d);
                if (Rilievo.Quota(p) > p.y) return false;
            }
            return true;
        }
    }
}
