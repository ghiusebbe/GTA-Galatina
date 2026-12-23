using System.Collections.Generic;
using System.Globalization;
using Salento.Core;
using Salento.Geo;
using UnityEngine;
using UnityEngine.Rendering;

namespace Salento.World
{
    /// <summary>
    /// Una cascata che si apre a orari fissi (campo "cascata" del luogo in world.json), come quella dell'Acquedotto a Leuca. Le forme
    /// dell'acqua stanno in un pezzo della libreria (Tools/modelli/leuca_cascata.py) con quattro materiali: "ferma" è l'acqua delle
    /// vasche, che c'è sempre; "schiuma" (nel letto), "velo" (dove cade) e "bolle" (nelle conche) sono l'acqua che scorre.
    /// All'apertura l'acqua scende dalla sorgente fino in fondo, alla chiusura smette dall'alto. Di notte i fari la colorano.
    /// Lontano dalla telecamera si ferma tutto.
    /// </summary>
    public class Cascata : MonoBehaviour
    {
        const float SiVede = 420f, SiSchizza = 40f, SiSente = 95f, Luci = 150f;     // metri dalla telecamera
        const float Discesa = 6f, Fronte = 3.5f;                                    // metri al secondo in cui scende la testa dell'acqua, e quanto è sfumata
        const float Raggio = 15f;                                                   // fin dove arriva un faro
        static readonly Color Giorno = new Color(0.95f, 0.98f, 1f), Notte = new Color(0.30f, 0.36f, 0.46f);
        // rosso, verde e gli altri colori delle serate d'estate
        static readonly Color[] Tinte = { new Color(1f, 0.30f, 0.26f), new Color(0.32f, 1f, 0.46f), new Color(0.36f, 0.56f, 1f), new Color(1f, 0.80f, 0.40f), new Color(0.86f, 0.42f, 1f) };

        class Lembo
        {
            public Mesh mesh;
            public Vector3[] punti;
            public Color32[] colori;
            public Color[] luce;            // il colore di ogni punto a quest'ora, senza l'apertura
            public Renderer disegno;
            public float forza;
        }

        static Material s_schiuma, s_velo, s_bolle;

        CascataData m_dati;
        readonly List<Lembo> m_lembi = new List<Lembo>();
        readonly List<Light> m_luci = new List<Light>();
        readonly List<Vector3> m_fari = new List<Vector3>();
        readonly List<Vector4> m_tonfi = new List<Vector4>();
        AudioSource m_suono;
        Transform m_cam;
        float m_cima, m_fondo, m_testa, m_coda, m_controllo, m_buio = -1f, m_gocce;
        bool m_vicino, m_schizza;
        Color m_colore = Giorno;

        /// <summary>L'acqua di un luogo della libreria, alla quota vera (p in piano, come il resto del luogo). Senza dati non fa niente.</summary>
        public static void Crea(Vector3 p, Quaternion r, Transform parent, CascataData dati, SalentoMaterials m)
        {
            if (dati == null || string.IsNullOrEmpty(dati.acqua) || !Application.isPlaying) return;
            var pezzi = OsmTownBuilder.Lib(m).Pezzi(dati.acqua);
            if (pezzi == null) return;
            var go = new GameObject("Cascata");
            go.transform.SetParent(parent, false);
            go.transform.SetPositionAndRotation(Rilievo.A(p), r);
            go.AddComponent<Cascata>().Prepara(pezzi, dati, m);
        }

        void Prepara(List<(Mesh mesh, Material mat)> pezzi, CascataData dati, SalentoMaterials m)
        {
            m_dati = dati;
            if (s_schiuma == null) s_schiuma = Acqua(3004);
            if (s_velo == null) s_velo = Acqua(3006);
            if (s_bolle == null) s_bolle = Acqua(3003);
            m_cima = float.MinValue;
            m_fondo = float.MaxValue;
            foreach (var (mesh, mat) in pezzi)
            {
                bool velo = mat.name.Contains("velo"), bolle = mat.name.Contains("bolle");
                if (!velo && !bolle && !mat.name.Contains("schiuma")) { Disegna("vasche", mesh, m.AcquaVasca); continue; }
                var l = new Lembo { punti = mesh.vertices, forza = velo ? 0.85f : bolle ? 0.6f : 0.95f };
                l.mesh = new Mesh { name = "cascata", vertices = l.punti, normals = mesh.normals, uv = mesh.uv, triangles = mesh.triangles, colors32 = l.colori = new Color32[l.punti.Length] };
                l.mesh.RecalculateBounds();
                l.mesh.MarkDynamic();
                l.luce = new Color[l.punti.Length];
                l.disegno = Disegna(velo ? "velo" : bolle ? "bolle" : "schiuma", l.mesh, velo ? s_velo : bolle ? s_bolle : s_schiuma);
                l.disegno.enabled = false;
                m_lembi.Add(l);
                m_cima = Mathf.Max(m_cima, l.mesh.bounds.max.y);
                m_fondo = Mathf.Min(m_fondo, l.mesh.bounds.min.y);
            }
            foreach (var f in Punti(dati.fari, 3))
            {
                m_fari.Add(new Vector3(f[0], f[1], f[2]));
                var l = new GameObject("faro").AddComponent<Light>();
                l.transform.SetParent(transform, false);
                l.transform.localPosition = m_fari[m_fari.Count - 1] + Vector3.up * 1.2f;
                l.type = LightType.Point;
                l.range = Raggio;
                l.intensity = 1.5f;
                l.shadows = LightShadows.None;
                l.enabled = false;
                m_luci.Add(l);
            }
            foreach (var t in Punti(dati.tonfi, 4)) m_tonfi.Add(new Vector4(t[0], t[1], t[2], t[3]));

            var s = new GameObject("rumore");
            s.transform.SetParent(transform, false);
            m_suono = s.AddComponent<AudioSource>();
            m_suono.playOnAwake = false;
            m_suono.loop = true;
            m_suono.spatialBlend = 1f;
            m_suono.dopplerLevel = 0f;
            m_suono.pitch = 0.72f;                                  // la stessa acqua della fontana, ma tanta di più
            m_suono.rolloffMode = AudioRolloffMode.Linear;
            m_suono.minDistance = 6f;
            m_suono.maxDistance = SiSente;

            // chi arriva durante lo spettacolo trova l'acqua già in fondo
            m_testa = m_coda = m_cima + Fronte;
            if (Aperta) m_testa = m_fondo - Fronte;
        }

        static Material Acqua(int coda)
        {
            var mat = Effetti.Materiale("cascata", false);
            mat.renderQueue = coda;
            if (mat.mainTexture != null) mat.mainTexture.wrapMode = TextureWrapMode.Repeat;
            return mat;
        }

        Renderer Disegna(string nome, Mesh mesh, Material mat)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(transform, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            return r;
        }

        void OnDestroy()
        {
            foreach (var l in m_lembi)
                if (l.mesh != null) SalentoWorld.SafeDestroy(l.mesh);
        }

        bool Aperta
        {
            get
            {
                if (SalentoAtmosphere.Instance == null) return false;
                float h = SalentoAtmosphere.Instance.Hours;
                return m_dati.dalle <= m_dati.alle ? h >= m_dati.dalle && h < m_dati.alle : h >= m_dati.dalle || h < m_dati.alle;
            }
        }

        /// <summary>C'è acqua che scorre da qualche parte: la testa è partita e la coda non è ancora in fondo.</summary>
        bool Scorre => m_testa < m_cima + Fronte && m_coda > m_fondo - Fronte;

        void Update()
        {
            m_controllo -= Time.deltaTime;
            if (m_controllo <= 0f)
            {
                m_controllo = 0.2f;
                Controlla(0.2f);
            }
            if (!m_vicino) return;
            float t = Time.time;
            s_schiuma.mainTextureOffset = new Vector2(Mathf.Sin(t * 0.7f) * 0.02f, Mathf.Repeat(t * 1.15f, 1f));
            s_bolle.mainTextureOffset = new Vector2(Mathf.Sin(t * 0.31f) * 0.12f, Mathf.Cos(t * 0.23f) * 0.12f);
            s_velo.mainTextureOffset = new Vector2(0f, Mathf.Repeat(t * 2.3f, 1f));
            if (m_schizza && m_tonfi.Count > 0) Schizza();
        }

        /// <summary>Cinque volte al secondo: ora, distanza dalla telecamera, luce, volume.</summary>
        void Controlla(float dt)
        {
            if (m_cam == null)
            {
                var cam = Camera.main;
                if (cam == null) return;
                m_cam = cam.transform;
            }
            bool mossa = false;
            if (Aperta)
            {
                if (m_coda < m_cima + Fronte) { m_testa = m_coda = m_cima + Fronte; mossa = true; }          // si era chiusa: riparte da capo
                if (m_testa > m_fondo - Fronte) { m_testa -= Discesa * dt; mossa = true; }
            }
            else if (Scorre) { m_coda -= Discesa * dt; mossa = true; }

            // il punto della cascata più vicino a chi guarda: da lì viene il rumore
            Vector3 qui = transform.InverseTransformPoint(m_cam.position), dove = m_fari.Count > 0 ? m_fari[0] : Vector3.zero;
            float dist = (dove - qui).magnitude;
            for (int i = 0; i + 1 < m_fari.Count; i++)
            {
                Vector3 a = m_fari[i], ab = m_fari[i + 1] - a;
                Vector3 q = a + ab * Mathf.Clamp01(Vector3.Dot(qui - a, ab) / Mathf.Max(0.01f, ab.sqrMagnitude));
                float d = (q - qui).magnitude;
                if (d < dist) { dist = d; dove = q; }
            }
            bool scorre = Scorre, vicino = scorre && dist < SiVede;
            m_schizza = vicino && dist < SiSchizza;
            if (vicino != m_vicino)
            {
                m_vicino = vicino;
                mossa = true;
                foreach (var l in m_lembi) l.disegno.enabled = vicino;
            }
            float buio = Mathf.Clamp01(Shader.GetGlobalFloat("_SalentoLampade"));      // lo stesso crepuscolo dei lampioni
            if (vicino)
            {
                bool cambia = Mathf.Abs(buio - m_buio) > 0.02f || (buio != m_buio && (buio == 0f || buio == 1f));
                if (cambia) Illumina(buio);
                if (cambia || mossa) Colora();
            }
            for (int i = 0; i < m_luci.Count; i++)
            {
                bool accesa = vicino && buio > 0.02f && dist < Luci && Bagnato(m_fari[i].y) > 0.5f;
                if (m_luci[i].enabled != accesa) m_luci[i].enabled = accesa;
                if (accesa) { m_luci[i].color = Tinte[i % Tinte.Length]; m_luci[i].intensity = 1.5f * buio; }
            }

            float volume = scorre && dist < SiSente ? Mathf.Clamp01(SalentoAudio.AmbienteVolume * 1.3f) * Bagnato(dove.y) : 0f;
            if (volume > 0.01f)
            {
                if (m_suono.clip == null) m_suono.clip = SalentoAudio.GetClip("fontana");
                m_suono.transform.localPosition = dove;
                m_suono.volume = volume;
                if (!m_suono.isPlaying && m_suono.clip != null) m_suono.Play();
            }
            else if (m_suono.isPlaying) m_suono.Stop();
        }

        /// <summary>Quanta acqua passa a questa altezza (0-1): sotto la testa che scende non è ancora arrivata, sopra la coda è finita.</summary>
        float Bagnato(float y) => Mathf.Clamp01((y - m_testa) / Fronte) * Mathf.Clamp01(1f - (y - m_coda) / Fronte);

        /// <summary>L'acqua non sente le luci della scena: il suo colore, coi fari accesi, si calcola qui quando cambia l'ora.</summary>
        void Illumina(float buio)
        {
            m_buio = buio;
            m_colore = Color.Lerp(Giorno, Notte, buio);
            foreach (var l in m_lembi)
                for (int i = 0; i < l.punti.Length; i++)
                {
                    Color c = m_colore;
                    for (int k = 0; k < m_fari.Count && buio > 0f; k++)
                    {
                        float a = 1f - (m_fari[k] - l.punti[i]).magnitude / (Raggio * 1.15f);
                        if (a > 0f) c += Tinte[k % Tinte.Length] * (a * a * 1.5f * buio);
                    }
                    l.luce[i] = c;
                }
        }

        void Colora()
        {
            foreach (var l in m_lembi)
            {
                for (int i = 0; i < l.punti.Length; i++)
                {
                    Color c = l.luce[i];
                    c.a = l.forza * Bagnato(l.punti[i].y);
                    l.colori[i] = c;
                }
                l.mesh.colors32 = l.colori;
            }
        }

        void Schizza()
        {
            m_gocce = Mathf.Min(m_gocce + Time.deltaTime * 70f, 8f);
            for (; m_gocce >= 1f; m_gocce -= 1f)
            {
                Vector4 t = m_tonfi[Random.Range(0, m_tonfi.Count)];
                if (Bagnato(t.y) < 0.5f) continue;
                var p = transform.TransformPoint(new Vector3(t.x, t.y, t.z) + transform.InverseTransformDirection(new Vector3(Random.Range(-t.w, t.w), 0f, Random.Range(-t.w, t.w))));
                Effetti.Schizzo(p, new Vector3(Random.Range(-1f, 1f), Random.Range(1.2f, 3f), Random.Range(-1f, 1f)), 0.1f, new Color(m_colore.r, m_colore.g, m_colore.b, 0.8f));
            }
        }

        static List<float[]> Punti(string elenco, int quanti)
        {
            var fuori = new List<float[]>();
            foreach (string voce in (elenco ?? "").Split(';'))
            {
                string[] n = voce.Split(',');
                if (n.Length < quanti) continue;
                var v = new float[quanti];
                bool ok = true;
                for (int i = 0; i < quanti; i++) ok &= float.TryParse(n[i], NumberStyles.Float, CultureInfo.InvariantCulture, out v[i]);
                if (ok) fuori.Add(v);
            }
            return fuori;
        }
    }
}
