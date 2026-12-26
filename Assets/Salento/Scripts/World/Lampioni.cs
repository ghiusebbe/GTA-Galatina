using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// I lampioni delle vie si accendono al tramonto con trucchi leggeri (pensati anche per i telefoni):
    /// - una "mappa di luce" vista dall'alto intorno alla telecamera (0.5 m per pixel) con la luce di tutti i lampioni:
    ///   lo shader Salento/Mondo di case e strade la legge e somma la luce al sodio a terra e sulla parte bassa dei muri;
    /// - una "corona" per lampione (alone girato verso la telecamera, come in GTA San Andreas), una mesh sola per paese;
    /// - poche luci vere, deboli, sui lampioni più vicini: servono a illuminare persone e auto.
    /// </summary>
    public class Lampioni : MonoBehaviour
    {
        static int Luci => Salento.Core.Cellulare.Lampioni;   // 6; sul telefono 3
        const float RaggioLuce = 13f;     // fin dove arriva la luce di un lampione (muri di fronte e piani alti compresi)
        const int Mappa = 1024;           // pixel per lato della mappa di luce
        const float Metro = 0.5f;         // metri per pixel: la mappa copre 512 x 512 m intorno alla telecamera
        const float Altezza = 3.3f;       // centro del vetro in Props/lampione.json (3,12-3,51 m)
        const float Portata = 60f;        // oltre, la luce si spegne piano piano (niente lampioni che "scattano")

        static readonly Dictionary<string, List<Vector3>> s_lampioni = new Dictionary<string, List<Vector3>>();

        public static void Add(string paese, Vector3 piede)
        {
            if (!s_lampioni.TryGetValue(paese, out var l)) s_lampioni[paese] = l = new List<Vector3>();
            l.Add(Rilievo.Su(piede) + Vector3.up * Altezza);
        }

        /// <summary>Lanterna già all'altezza giusta (quelle a muro dei vicoli).</summary>
        public static void AddTesta(string paese, Vector3 testa)
        {
            if (!s_lampioni.TryGetValue(paese, out var l)) s_lampioni[paese] = l = new List<Vector3>();
            l.Add(Rilievo.Su(testa));
        }

        public static void Clear(string paese)
        {
            s_lampioni.Remove(paese);
            s_fatti.Remove(paese);
            s_mappaVecchia = true;
            if (s_mesh.TryGetValue(paese, out var go)) { if (go != null) Destroy(go); s_mesh.Remove(paese); }
        }

        static readonly Dictionary<string, GameObject> s_mesh = new Dictionary<string, GameObject>();
        static readonly Dictionary<string, int> s_fatti = new Dictionary<string, int>();
        static Material s_corona;
        static bool s_mappaVecchia = true;

        /// <summary>Le corone di un paese: una mesh sola, i quadrati si aprono verso la telecamera nello shader.</summary>
        void Costruisci(string paese, List<Vector3> teste)
        {
            if (s_corona == null)
            {
                var sc = Resources.Load<Shader>("Salento/LampCorona");
                if (sc == null) return;
                s_corona = new Material(sc);
            }
            var vc = new List<Vector3>(teste.Count * 4); var uc = new List<Vector2>(teste.Count * 4); var tc = new List<int>(teste.Count * 6);
            var angoli = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
            foreach (var t in teste)
            {
                int b = vc.Count;
                foreach (var a in angoli) { vc.Add(t); uc.Add(a); }
                tc.AddRange(new[] { b, b + 1, b + 2, b, b + 2, b + 3 });
            }
            var root = new GameObject("Luci lampioni " + paese);
            root.transform.SetParent(transform, false);
            Parte(root, "Corone", vc, uc, tc, s_corona, 3f);
            s_mesh[paese] = root;
            s_mappaVecchia = true;
        }

        Texture2D m_mappa;
        Color32[] m_pixel;
        float[] m_forza;
        Vector2 m_centro = new Vector2(1e9f, 1e9f);

        /// <summary>Ridisegna la mappa di luce centrata sulla telecamera: ogni cella entro RaggioLuce da un lampione
        /// ricorda il lampione più vicino (R = c'è, G = quota della lanterna, BA = scarto x/z dalla cella).
        /// Si rifà quando ti sposti di 100 m o cambia un paese.</summary>
        // ponytail: ridisegna tutta la mappa in un colpo e tiene un lampione per cella (il più vicino), da spezzare su più fotogrammi se sui telefoni scatta
        void DisegnaMappa(Vector3 cam)
        {
            if (m_mappa == null)
            {
                // Point: ogni cella dice esattamente qual è la sua lanterna (mediare due lanterne darebbe una posizione sbagliata)
                m_mappa = new Texture2D(Mappa, Mappa, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Point, name = "Mappa luce lampioni" };
                m_pixel = new Color32[Mappa * Mappa];
                m_forza = new float[Mappa * Mappa];
            }
            System.Array.Clear(m_pixel, 0, m_pixel.Length);
            for (int k = 0; k < m_forza.Length; k++) m_forza[k] = float.MaxValue;   // qui: distanza al quadrato dal lampione scelto
            m_centro = new Vector2(cam.x, cam.z);
            float lato = Mappa * Metro;
            Vector2 o = m_centro - new Vector2(lato, lato) * 0.5f;
            float base_ = cam.y - 60f;                 // G 0..1 = quota da cam-60 a cam+60 m
            int rpx = Mathf.CeilToInt(RaggioLuce / Metro);
            foreach (var kv in s_lampioni)
            {
                for (int i = 0; i < kv.Value.Count; i++)
                {
                    var t = kv.Value[i];
                    float fx = (t.x - o.x) / Metro - 0.5f, fy = (t.z - o.y) / Metro - 0.5f;   // in celle, dal centro della cella 0
                    int cx = Mathf.RoundToInt(fx), cy = Mathf.RoundToInt(fy);
                    if (cx < -rpx || cy < -rpx || cx >= Mappa + rpx || cy >= Mappa + rpx) continue;
                    byte g = (byte)Mathf.Clamp(Mathf.RoundToInt((t.y - base_) / 120f * 255f), 0, 255);
                    for (int y = Mathf.Max(0, cy - rpx); y <= Mathf.Min(Mappa - 1, cy + rpx); y++)
                        for (int x = Mathf.Max(0, cx - rpx); x <= Mathf.Min(Mappa - 1, cx + rpx); x++)
                        {
                            float dx = fx - x, dy = fy - y, d2 = dx * dx + dy * dy;
                            int k = y * Mappa + x;
                            if (d2 >= rpx * rpx || d2 >= m_forza[k]) continue;
                            m_forza[k] = d2;
                            m_pixel[k] = new Color32(255, g,
                                (byte)Mathf.Clamp(Mathf.RoundToInt((dx * Metro / RaggioLuce * 0.5f + 0.5f) * 255f), 0, 255),
                                (byte)Mathf.Clamp(Mathf.RoundToInt((dy * Metro / RaggioLuce * 0.5f + 0.5f) * 255f), 0, 255));
                        }
                }
            }
            m_mappa.SetPixels32(m_pixel);
            m_mappa.Apply(false);
            Shader.SetGlobalTexture("_SalentoLuce", m_mappa);
            Shader.SetGlobalVector("_SalentoLuceRect", new Vector4(o.x, o.y, 1f / lato, 1f / lato));
            Shader.SetGlobalVector("_SalentoLuceTerra", new Vector4(base_, 120f, RaggioLuce, Mappa));
            s_mappaVecchia = false;
        }

        static void Parte(GameObject root, string nome, List<Vector3> v, List<Vector2> uv, List<int> tri, Material mat, float margine)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(root.transform, false);
            var m = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            m.RecalculateBounds();
            var bb = m.bounds; bb.Expand(margine * 2f); m.bounds = bb;   // le corone si aprono nel vertex shader
            go.AddComponent<MeshFilter>().sharedMesh = m;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
        }

        readonly Light[] m_luci = new Light[Luci];
        readonly List<(float d, Vector3 p)> m_vicini = new List<(float, Vector3)>();
        float m_prossimo;
        float m_accesi = -1f;

        /// <summary>0 di giorno, 1 di notte: come i crepuscolari veri, seguono il sole (stessa altezza di SalentoAtmosphere)
        /// e si accendono quando scende sotto i 16°, del tutto a 4°.</summary>
        static float Buio(float h)
        {
            float elevazione = Mathf.Sin((h / 24f - 0.25f) * Mathf.PI * 2f) * 65f + 16f;
            return Mathf.InverseLerp(16f, 4f, elevazione);
        }

        /// <summary>Luce al sodio delle vie (moltiplica il colore delle superfici nello shader Salento/Mondo).</summary>
        public static Color Colore = new Color(1.25f, 0.78f, 0.36f);

        void Start()
        {
            for (int i = 0; i < Luci; i++)
            {
                var l = new GameObject("Lampione " + i).AddComponent<Light>();
                l.transform.SetParent(transform, false);
                l.type = LightType.Spot;
                l.spotAngle = 135f;
                l.innerSpotAngle = 70f;
                l.range = 9f;
                l.color = new Color(1f, 0.76f, 0.46f);
                l.renderMode = LightRenderMode.ForcePixel;
                // sul telefono niente ombre dai lampioni: quelle di una luce a cono costano un disegno in più di tutto quello che illumina
                l.shadows = i < 1 && !Salento.Core.Cellulare.Attivo ? LightShadows.Soft : LightShadows.None;
                l.shadowStrength = 0.8f;
                l.enabled = false;
                m_luci[i] = l;
            }
        }

        void Update()
        {
            var atmo = SalentoAtmosphere.Instance;
            var cam = Camera.main;
            float buio = atmo != null ? Buio(atmo.Hours) : 0f;
            Vetro(buio);
            Shader.SetGlobalFloat("_SalentoLampade", buio);
            Shader.SetGlobalColor("_SalentoLuceColore", Colore);
            if (cam != null && (s_mappaVecchia || (new Vector2(cam.transform.position.x, cam.transform.position.z) - m_centro).sqrMagnitude > 100f * 100f))
                DisegnaMappa(cam.transform.position);
            // un paese per fotogramma, e solo a paese finito: mentre si costruisce i lampioni arrivano a pezzi, e rifare
            // corone e mappa di luce a ogni pezzo costava 10 ms a fotogramma (Lecce, 15/12/2026)
            var mondo = SalentoWorld.Instance;
            foreach (var kv in s_lampioni)
                if ((!s_fatti.TryGetValue(kv.Key, out int n) || n != kv.Value.Count)
                    && (mondo == null || mondo.IsTownLoaded(kv.Key) || mondo.Data?.GetTown(kv.Key) == null))   // aeroporto, lidi, luoghi fuori paese: non c'è un paese da aspettare
                {
                    if (s_mesh.TryGetValue(kv.Key, out var vecchio) && vecchio != null) Destroy(vecchio);
                    s_fatti[kv.Key] = kv.Value.Count;
                    Costruisci(kv.Key, kv.Value);
                    break;
                }
            if (buio <= 0f || cam == null)
            {
                foreach (var l in m_luci) if (l != null) l.enabled = false;
                return;
            }
            if (Time.time >= m_prossimo)
            {
                m_prossimo = Time.time + 0.25f;
                // ponytail: scorre tutti i lampioni dei paesi caricati ogni 0.25 s (qualche migliaio), griglia se diventano decine di migliaia
                Vector3 c = cam.transform.position;
                m_vicini.Clear();
                foreach (var lista in s_lampioni.Values)
                    foreach (var p in lista)
                    {
                        float d = (p - c).sqrMagnitude;
                        if (d < Portata * Portata) m_vicini.Add((d, p));
                    }
                m_vicini.Sort((a, b) => a.d.CompareTo(b.d));
                for (int i = 0; i < Luci; i++)
                {
                    var l = m_luci[i];
                    if (i >= m_vicini.Count) { l.enabled = false; continue; }
                    l.transform.SetPositionAndRotation(m_vicini[i].p, Quaternion.LookRotation(Vector3.down, Vector3.forward));
                    l.enabled = true;
                }
            }
            for (int i = 0; i < Luci; i++)
            {
                var l = m_luci[i];
                if (!l.enabled) continue;
                float d = Vector3.Distance(l.transform.position, cam.transform.position);
                l.intensity = 0.9f * buio * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(Portata * 0.7f, Portata, d)));
            }
        }

        /// <summary>Il vetro delle lanterne si accende (emissione), così anche i lampioni lontani si vedono accesi.</summary>
        void Vetro(float buio)
        {
            if (Mathf.Abs(buio - m_accesi) < 0.02f) return;
            m_accesi = buio;
            var mats = SalentoWorld.Instance != null ? SalentoWorld.Instance.Materials : null;
            if (mats == null) return;
            var m = mats.Lanterna;
            if (buio > 0f) m.EnableKeyword("_EMISSION"); else m.DisableKeyword("_EMISSION");
            m.SetColor("_EmissionColor", new Color(1f, 0.78f, 0.45f) * (2.2f * buio));
        }
    }
}
