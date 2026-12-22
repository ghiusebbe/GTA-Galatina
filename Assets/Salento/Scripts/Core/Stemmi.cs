using System.Collections.Generic;
using Salento.Missions;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Stemma della marca sul muso e scritta del modello sul portellone, fatti con l'IA (Tools/grafiche_ia/marche).
    /// Immagini: Resources/Salento/Marche/&lt;marca&gt;.png e Marche/scritte/&lt;modello&gt;.png (nomi in minuscolo, spazi → _).
    /// Dove attaccarli lo dice Resources/Salento/stemmi_veicoli.json, misurato sui modelli da Tools/posa_stemmi.py:
    /// misure nel sistema delle ruote (f avanti, u su, l verso Ruota1, pitch in gradi), più il pezzo su cui stanno,
    /// così lo stemma segue il paraurti o la mascherina quando si storcono o cadono.
    /// </summary>
    public static class Stemmi
    {
        [System.Serializable] class Punto { public float f, u, l, pitch; public string su; }
        [System.Serializable] class Voce { public int model; public Punto ant, post; }
        [System.Serializable] class Elenco { public List<Voce> veicoli; }

        static Dictionary<int, Voce> s_dati;
        static readonly Dictionary<Texture2D, Material> s_mat = new Dictionary<Texture2D, Material>();
        static Shader s_shader;

        public static void Attacca(Transform car, Transform visual, int model, string kind)
        {
            if (visual == null) return;
            var e = VehicleCatalog.GetEntry(model);
            var v = Dati(model);
            if (e == null || v == null) return;

            var w = new Vector3[4];
            if (!Ruote(car, visual, w, out Vector3 c, out Vector3 fwd)) return;
            Vector3 lat = w[1] - w[0]; lat -= fwd * Vector3.Dot(lat, fwd); lat.y = 0f; lat.Normalize();

            // stemma davanti (non sulle moto: lì va sul serbatoio, da fare)
            if (kind != "moto" && Valido(v.ant))
            {
                var tex = Resources.Load<Texture2D>("Salento/Marche/" + Nome(e.marca));
                // misura "a superficie": uno stemma largo (Iveko) o alto (Maserotti) occupa quanto uno quadrato di lato m
                float m = kind == "bus" || kind == "camion" ? 0.26f : kind == "trattore" ? 0.22f
                        : kind == "furgone" || kind == "ape" ? 0.17f : 0.14f;
                if (tex != null)
                {
                    float asp = tex.width / Mathf.Max(1f, tex.height);
                    Metti(car, visual, v.ant, c, fwd, lat, fwd, m * Mathf.Sqrt(asp), tex, "Stemma");
                }
            }
            // scritta del modello dietro, sulle auto e sui furgoni
            if ((kind == "auto" || kind == "furgone") && Valido(v.post) && !string.IsNullOrEmpty(e.modello))
            {
                var tex = Resources.Load<Texture2D>("Salento/Marche/scritte/" + Nome(e.modello));
                if (tex != null)
                {
                    float larg = Mathf.Min(0.35f, 0.035f * tex.width / Mathf.Max(1f, tex.height));
                    Metti(car, visual, v.post, c, fwd, lat, -fwd, larg, tex, "Scritta");
                }
            }
        }

        /// <summary>Il sistema delle ruote, nello spazio dell'auto: le quattro ruote, il loro centro e la direzione in avanti.</summary>
        internal static bool Ruote(Transform car, Transform visual, Vector3[] w, out Vector3 c, out Vector3 fwd)
        {
            c = fwd = Vector3.zero;
            for (int i = 0; i < 4; i++)
            {
                var t = Deep(visual, "Ruota" + i);
                if (t == null) return false;
                w[i] = car.InverseTransformPoint(t.position);
            }
            c = (w[0] + w[1] + w[2] + w[3]) / 4f;
            fwd = (w[0] + w[1] - w[2] - w[3]) / 2f; fwd.y = 0f; fwd.Normalize();
            return true;
        }

        static bool Valido(Punto p) => p != null && !string.IsNullOrEmpty(p.su);

        /// <summary>"Alfa Remo" → "alfa_remo", come i nomi dei file in Resources/Salento/Marche.</summary>
        public static string Nome(string s)
        {
            var sb = new System.Text.StringBuilder();
            foreach (char ch in s.ToLowerInvariant().Replace('ì', 'i').Replace('à', 'a').Replace('è', 'e').Replace('ò', 'o').Replace('ù', 'u'))
                sb.Append(char.IsLetterOrDigit(ch) ? ch : '_');
            return System.Text.RegularExpressions.Regex.Replace(sb.ToString(), "_+", "_").Trim('_');
        }

        static void Metti(Transform car, Transform visual, Punto p, Vector3 c, Vector3 fwd, Vector3 lat, Vector3 fuori,
                          float larg, Texture2D tex, string nome)
        {
            float a = p.pitch * Mathf.Deg2Rad;
            Vector3 n = fuori * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a);              // normale della superficie
            Vector3 pos = c + fwd * p.f + Vector3.up * p.u + lat * p.l + n * 0.004f;   // appena staccato, niente sfarfallio

            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);                    // il Quad si vede dal lato -Z
            q.name = nome;
            var col = q.GetComponent<Collider>();
            if (Application.isPlaying) Object.Destroy(col); else Object.DestroyImmediate(col);
            q.transform.SetPositionAndRotation(car.TransformPoint(pos),
                car.rotation * Quaternion.LookRotation(-n, Vector3.ProjectOnPlane(Vector3.up, n)));
            q.transform.localScale = new Vector3(larg, larg * tex.height / Mathf.Max(1f, tex.width), 1f);
            q.transform.SetParent(Deep(visual, p.su) ?? visual, true);

            var r = q.GetComponent<MeshRenderer>();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.sharedMaterial = Materiale(tex);
        }

        static Material Materiale(Texture2D tex)
        {
            if (s_mat.TryGetValue(tex, out var m) && m != null) return m;
            if (s_shader == null)
                s_shader = Shader.Find("Unlit/Transparent") ?? Shader.Find("Unlit/Texture") ?? Shader.Find("Standard");
            m = new Material(s_shader) { mainTexture = tex, name = "stemma_" + tex.name };
            s_mat[tex] = m;
            return m;
        }

        static Voce Dati(int model)
        {
            if (s_dati == null)
            {
                s_dati = new Dictionary<int, Voce>();
                var ta = Resources.Load<TextAsset>("Salento/stemmi_veicoli");
                var el = ta != null ? JsonUtility.FromJson<Elenco>(ta.text) : null;
                if (el?.veicoli != null)
                    foreach (var v in el.veicoli) s_dati[v.model] = v;
            }
            return s_dati.TryGetValue(model, out var x) ? x : null;
        }

        internal static Transform Deep(Transform t, string name)
        {
            if (t.name == name) return t;
            foreach (Transform ch in t)
            {
                var r = Deep(ch, name);
                if (r != null) return r;
            }
            return null;
        }
    }
}
