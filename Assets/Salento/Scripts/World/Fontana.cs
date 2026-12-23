using System.Collections.Generic;
using System.Globalization;
using Salento.Core;
using Salento.Geo;
using UnityEngine;
using UnityEngine.Rendering;

namespace Salento.World
{
    /// <summary>
    /// Acqua viva nella vasca di un modello 3D, dal campo "fontana" del luogo in world.json: pelo dell'acqua increspato, zampilli
    /// a calice che salgono e ricadono (la forma viene dalla fisica del getto, il disegno ci scorre sopra alla velocità vera),
    /// gocce e cerchi, rumore d'acqua da vicino e, di notte, i fari sott'acqua. Lontano dalla telecamera si ferma tutto.
    /// </summary>
    public class Fontana : MonoBehaviour
    {
        const float SiVede = 140f, SiSchizza = 45f, SiSente = 30f;     // metri dalla telecamera
        const int Spicchi = 18, Fette = 14;                            // facce di un calice: attorno e lungo il getto
        const float Giro = 0.22f;                                      // secondi in cui l'acqua percorre un disegno intero

        static readonly Color LuceGiorno = new Color(0.96f, 0.98f, 1f), LuceNotte = new Color(0.50f, 0.72f, 0.66f);
        static readonly Color Faro = new Color(0.62f, 1f, 0.86f);

        static Material s_velo, s_alone;

        FontanaData m_dati;
        Transform[] m_getti;
        Mesh m_calice, m_aloni, m_specchio;
        Color32[] m_coloriCalice, m_coloriAloni;
        float[] m_alfaCalice, m_alfaAloni;
        Renderer m_disegnoAloni;
        Light m_luce;
        AudioSource m_suono;
        Transform m_cam;
        float m_salita, m_versoFuori, m_controllo, m_gocce, m_cerchi, m_buio = -1f;
        bool m_vicino = true, m_schizza;
        Color m_colore = LuceGiorno;

        /// <summary>Mette l'acqua nel modello appena posato. Senza dati (raggio 0) non fa niente.</summary>
        public static void Crea(Transform modello, FontanaData dati, SalentoMaterials m)
        {
            if (dati == null || dati.raggio <= 0f) return;
            var go = new GameObject("Fontana");
            go.transform.SetParent(modello.parent, false);              // accanto al modello, non dentro: non ne eredita la scala
            go.transform.SetPositionAndRotation(modello.position, modello.rotation);
            go.AddComponent<Fontana>().Prepara(dati, m);
        }

        void Prepara(FontanaData dati, SalentoMaterials m)
        {
            m_dati = dati;
            if (s_velo == null)
            {
                s_velo = Effetti.Materiale("acqua", false);
                s_velo.renderQueue = 3006;                              // sopra il pelo dell'acqua e i cerchi
                if (s_velo.mainTexture != null) s_velo.mainTexture.wrapMode = TextureWrapMode.Repeat;
            }
            if (s_alone == null) s_alone = Effetti.Materiale("alone", true);

            m_specchio = Specchio(dati.raggio + 0.02f, Punti(dati.specchio, 2));
            Pezzo("acqua", m_specchio, m.AcquaVasca, new Vector3(0f, dati.acqua, 0f));

            // un getto lanciato in alto: sale di "alto", poi cade fino all'acqua, sempre allargandosi
            const float g = 9.81f;
            m_salita = Mathf.Sqrt(2f * dati.alto / g);
            float volo = m_salita + Mathf.Sqrt(2f * Mathf.Max(0.02f, dati.alto + dati.ugello - dati.acqua) / g);
            m_versoFuori = dati.largo / volo;
            m_calice = Calice(volo, g);
            var punti = Punti(dati.getti, 2);
            m_getti = new Transform[punti.Count];
            for (int i = 0; i < m_getti.Length; i++)
            {
                m_getti[i] = Pezzo("getto", m_calice, s_velo, new Vector3(punti[i][0], dati.acqua, -punti[i][1])).transform;
                m_getti[i].localRotation = Quaternion.Euler(0f, i * 97f, 0f);
            }

            var fari = Punti(dati.fari, 3);
            if (fari.Count > 0)
            {
                m_aloni = Aloni(fari);
                m_disegnoAloni = Pezzo("aloni", m_aloni, s_alone, new Vector3(0f, dati.acqua + 0.006f, 0f)).GetComponent<Renderer>();
                var l = new GameObject("faro");
                l.transform.SetParent(transform, false);
                l.transform.localPosition = new Vector3(fari[0][0], dati.acqua + 0.2f, -fari[0][1]);
                m_luce = l.AddComponent<Light>();
                m_luce.type = LightType.Point;
                m_luce.range = dati.raggio * 1.9f;
                m_luce.color = Faro;
                m_luce.shadows = LightShadows.None;
                m_luce.enabled = false;
            }

            m_suono = gameObject.AddComponent<AudioSource>();
            m_suono.playOnAwake = false;
            m_suono.loop = true;
            m_suono.spatialBlend = 1f;
            m_suono.dopplerLevel = 0f;
            m_suono.rolloffMode = AudioRolloffMode.Linear;
            m_suono.minDistance = dati.raggio;
            m_suono.maxDistance = SiSente;
            Colora(0f);
        }

        void OnDestroy()
        {
            foreach (var mesh in new[] { m_calice, m_aloni, m_specchio })
                if (mesh != null) SalentoWorld.SafeDestroy(mesh);
        }

        void Update()
        {
            m_controllo -= Time.deltaTime;
            if (m_controllo <= 0f)
            {
                m_controllo = 0.25f;
                Controlla();
            }
            if (!m_vicino) return;

            float t = Time.time;
            s_velo.mainTextureOffset = new Vector2(0f, -Mathf.Repeat(t / Giro, 1f));
            for (int i = 0; i < m_getti.Length; i++)                    // la pressione non è mai ferma: ogni getto respira per conto suo
            {
                float su = Mathf.PerlinNoise(t * 2.3f, i * 7.7f) - 0.5f, giu = Mathf.PerlinNoise(i * 3.1f, t * 1.7f) - 0.5f;
                m_getti[i].localScale = new Vector3(1f + giu * 0.12f, 1f + su * 0.16f, 1f + giu * 0.12f);
            }
            if (m_schizza && m_getti.Length > 0) Schizza();
        }

        /// <summary>Quattro volte al secondo: distanza dalla telecamera, giorno o notte, volume.</summary>
        void Controlla()
        {
            if (m_cam == null)
            {
                var cam = Camera.main;
                if (cam == null) return;
                m_cam = cam.transform;
            }
            float dist = (m_cam.position - transform.position).magnitude;
            m_schizza = dist < SiSchizza;
            bool vicino = dist < SiVede;
            if (vicino != m_vicino)
            {
                m_vicino = vicino;
                foreach (var g in m_getti) g.gameObject.SetActive(vicino);
            }
            float buio = Mathf.Clamp01(Shader.GetGlobalFloat("_SalentoLampade"));      // lo stesso crepuscolo dei lampioni
            if (Mathf.Abs(buio - m_buio) > 0.02f || (buio != m_buio && (buio == 0f || buio == 1f))) Colora(buio);
            if (m_disegnoAloni != null) m_disegnoAloni.enabled = vicino && buio > 0.02f;
            if (m_luce != null) m_luce.enabled = vicino && buio > 0.02f;

            bool siSente = dist < SiSente;
            if (siSente)
            {
                if (m_suono.clip == null) m_suono.clip = SalentoAudio.GetClip("fontana");
                m_suono.volume = Mathf.Clamp01(SalentoAudio.AmbienteVolume * 0.9f);
                if (!m_suono.isPlaying && m_suono.clip != null) m_suono.Play();
            }
            else if (m_suono.isPlaying) m_suono.Stop();
        }

        void Schizza()
        {
            m_gocce += Time.deltaTime * 16f * m_getti.Length;
            m_cerchi += Time.deltaTime * 7f * m_getti.Length;
            for (int n = 0; m_gocce >= 1f; m_gocce -= 1f)
            {
                if (++n > 6) { m_gocce = 0f; break; }                   // dopo uno scatto lungo niente raffiche
                float a = Random.value * 6.2832f, t = m_salita * Random.Range(0.75f, 1.25f), r = m_versoFuori * t;
                var fuori = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var sotto = m_getti[Random.Range(0, m_getti.Length)].position;
                float h = m_dati.ugello - m_dati.acqua + m_dati.alto - 4.905f * (t - m_salita) * (t - m_salita);
                Effetti.Schizzo(sotto + fuori * r + Vector3.up * h,
                    fuori * m_versoFuori * Random.Range(0.8f, 1.7f) + Vector3.up * Random.Range(-0.2f, 0.7f),
                    h, new Color(m_colore.r, m_colore.g, m_colore.b, 0.85f));
            }
            for (int n = 0; m_cerchi >= 1f; m_cerchi -= 1f)
            {
                if (++n > 4) { m_cerchi = 0f; break; }
                float a = Random.value * 6.2832f, r = m_dati.largo * Random.Range(0.8f, 1.25f);
                var p = m_getti[Random.Range(0, m_getti.Length)].position;
                p += new Vector3(Mathf.Cos(a) * r, 0.008f, Mathf.Sin(a) * r);
                Effetti.CerchioAcqua(p, Random.Range(0.25f, 0.6f), new Color(m_colore.r, m_colore.g, m_colore.b, 0.45f));
            }
        }

        /// <summary>Veli e aloni non sentono le luci della scena: il colore glielo si dà qui quando cambia l'ora.</summary>
        void Colora(float buio)
        {
            m_buio = buio;
            m_colore = Color.Lerp(LuceGiorno, LuceNotte, buio);
            Color32 c = m_colore;
            for (int i = 0; i < m_coloriCalice.Length; i++)
            {
                c.a = (byte)(m_alfaCalice[i] * 255f);
                m_coloriCalice[i] = c;
            }
            m_calice.colors32 = m_coloriCalice;
            if (m_aloni == null) return;
            c = Faro;
            for (int i = 0; i < m_coloriAloni.Length; i++)
            {
                c.a = (byte)(m_alfaAloni[i] * buio * 255f);
                m_coloriAloni[i] = c;
            }
            m_aloni.colors32 = m_coloriAloni;
            m_luce.intensity = 1.8f * buio;
        }

        // ------------------------------------------------------------------ forme

        GameObject Pezzo(string nome, Mesh mesh, Material mat, Vector3 dove)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(transform, false);
            go.transform.localPosition = dove;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            return go;
        }

        /// <summary>Pelo dell'acqua: un disco o, se la vasca non è tonda, il ventaglio dal centro ai punti (x, d) del suo contorno.</summary>
        static Mesh Specchio(float raggio, List<float[]> contorno)
        {
            bool tondo = contorno.Count < 3;
            int n = tondo ? 48 : contorno.Count;
            var v = new Vector3[n + 1];
            var su = new Vector3[n + 1];
            var t = new int[n * 3];
            su[n] = Vector3.up;                                         // il centro è l'ultimo
            float area = 0f;
            for (int i = 0; i < n; i++)
            {
                float a = i * 6.2832f / n;
                v[i] = tondo ? new Vector3(Mathf.Cos(a) * raggio, 0f, Mathf.Sin(a) * raggio) : new Vector3(contorno[i][0], 0f, -contorno[i][1]);
                su[i] = Vector3.up;
            }
            for (int i = 0; i < n; i++) area += v[i].x * v[(i + 1) % n].z - v[(i + 1) % n].x * v[i].z;
            for (int i = 0; i < n; i++)                                 // il lato che si vede guarda in su, in qualunque verso giri il contorno
            {
                int dopo = (i + 1) % n;
                t[i * 3] = n;
                t[i * 3 + 1] = area > 0f ? dopo : i;
                t[i * 3 + 2] = area > 0f ? i : dopo;
            }
            return new Mesh { name = "fontana_acqua", vertices = v, normals = su, triangles = t };
        }

        /// <summary>
        /// Zampillo a calice, con l'origine sul pelo dell'acqua, sotto l'ugello (lì resta fermo quando il getto si alza e si abbassa): due veli uno dentro l'altro e, dove ricadono, la schiuma che si
        /// allarga. La V della texture è il tempo di volo: scorrendo a velocità costante l'acqua rallenta in cima e accelera cadendo.
        /// </summary>
        Mesh Calice(float volo, float g)
        {
            var v = new List<Vector3>();
            var uv = new List<Vector2>();
            var alfa = new List<float>();
            var t = new List<int>();
            float vy = g * m_salita, bocca = m_dati.ugello - m_dati.acqua;
            for (int velo = 0; velo < 3; velo++)
            {
                bool schiuma = velo == 2;
                int fette = schiuma ? 3 : Fette, da = v.Count;
                for (int j = 0; j <= fette; j++)
                {
                    float u = (float)j / fette, s = u * volo;
                    float r = schiuma ? m_dati.largo * Mathf.Lerp(0.75f, 1.75f, u) : 0.024f + m_versoFuori * s * (velo == 0 ? 1f : 0.86f);
                    float y = schiuma ? 0.010f : Mathf.Max(0f, bocca + vy * s - 0.5f * g * s * s) * (velo == 0 ? 1f : 0.95f);
                    if (j == 0 && !schiuma) y = bocca - 0.04f;            // parte da dentro l'ugello
                    // il velo è pieno alla bocca e sull'orlo, dove si arriccia, e si strappa cadendo
                    float a = schiuma ? 0.55f * (1f - u) * (j == 0 ? 0.6f : 1f)
                        : Mathf.Lerp(0.95f, 0.42f, u) + 0.30f * Mathf.Exp(-Mathf.Pow((s - m_salita) / 0.06f, 2f));
                    for (int i = 0; i <= Spicchi; i++)
                    {
                        float ang = i * 6.2832f / Spicchi;
                        v.Add(new Vector3(Mathf.Cos(ang) * r, y, Mathf.Sin(ang) * r));
                        uv.Add(new Vector2((float)i / Spicchi * (velo == 1 ? 3f : 2f) + velo * 0.37f, (schiuma ? 0.12f * u : s) / Giro + velo * 0.5f));
                        alfa.Add(Mathf.Clamp01(velo == 1 ? a * 0.7f : a));
                    }
                }
                int riga = Spicchi + 1;
                for (int j = 0; j < fette; j++)
                    for (int i = 0; i < Spicchi; i++)
                    {
                        int k = da + j * riga + i;
                        t.Add(k); t.Add(k + riga); t.Add(k + 1);
                        t.Add(k + 1); t.Add(k + riga); t.Add(k + riga + 1);
                    }
            }
            m_alfaCalice = alfa.ToArray();
            m_coloriCalice = new Color32[m_alfaCalice.Length];
            var mesh = new Mesh { name = "fontana_getto" };
            mesh.SetVertices(v);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(t, 0);
            mesh.RecalculateBounds();
            mesh.MarkDynamic();
            return mesh;
        }

        /// <summary>Chiarore dei fari visto attraverso l'acqua: un ventaglio per faro, tagliato dove incontra il muro della vasca.</summary>
        Mesh Aloni(List<float[]> fari)
        {
            const int n = 20;
            var v = new Vector3[fari.Count * (n + 1)];
            var uv = new Vector2[v.Length];
            var t = new int[fari.Count * n * 3];
            m_alfaAloni = new float[v.Length];
            m_coloriAloni = new Color32[v.Length];
            for (int i = 0; i < fari.Count; i++)
            {
                int o = i * (n + 1);
                var c = new Vector2(fari[i][0], -fari[i][1]);
                for (int k = 0; k <= n; k++)                            // l'ultimo è il centro
                {
                    float a = k * 6.2832f / n, r = 0f;
                    var d = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    if (k < n)
                    {
                        float lungo = Vector2.Dot(c, d);
                        float muro = Mathf.Sqrt(Mathf.Max(0f, lungo * lungo - c.sqrMagnitude + m_dati.raggio * m_dati.raggio)) - lungo;
                        r = Mathf.Min(fari[i][2], muro);
                    }
                    v[o + k] = new Vector3(c.x + d.x * r, 0f, c.y + d.y * r);
                    uv[o + k] = new Vector2(0.5f, 0.5f) + d * (0.5f * r / Mathf.Max(0.01f, fari[i][2]));
                    m_alfaAloni[o + k] = 0.8f;
                    if (k == n) continue;
                    int q = (i * n + k) * 3;
                    t[q] = o + n; t[q + 1] = o + (k + 1) % n; t[q + 2] = o + k;
                }
            }
            return new Mesh { name = "fontana_aloni", vertices = v, uv = uv, triangles = t };
        }

        /// <summary>"a,b;a,b;..." con almeno "quanti" numeri per voce; le voci sbagliate si saltano.</summary>
        static List<float[]> Punti(string testo, int quanti)
        {
            var punti = new List<float[]>();
            if (string.IsNullOrEmpty(testo)) return punti;
            foreach (string voce in testo.Split(';'))
            {
                string[] n = voce.Split(',');
                if (n.Length < quanti) continue;
                var p = new float[quanti];
                bool buona = true;
                for (int i = 0; i < quanti; i++)
                    buona &= float.TryParse(n[i], NumberStyles.Float, CultureInfo.InvariantCulture, out p[i]);
                if (buona) punti.Add(p);
            }
            return punti;
        }
    }
}
