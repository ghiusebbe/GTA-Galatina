using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Materiali creati a runtime (niente asset binari nel repo): palette del Salento.
    /// NB: per le build aggiungere "Standard" in Project Settings > Graphics > Always Included Shaders.
    /// </summary>
    public class SalentoMaterials
    {
        readonly Dictionary<string, Material> m_cache = new Dictionary<string, Material>();

        static Shader FindShader()
        {
            foreach (var n in new[] { "Standard", "Legacy Shaders/Diffuse", "Diffuse", "Unlit/Color" })
            {
                var s = Shader.Find(n);
                if (s != null) return s;
            }
            return null;
        }

        static Shader s_shader;
        static Shader Shader_ => s_shader != null ? s_shader : (s_shader = FindShader());

        public Material Get(string name, Color color, float smoothness = 0.1f, Texture2D tex = null, float alpha = 1f)
        {
            if (m_cache.TryGetValue(name, out var m)) return m;
            m = new Material(Shader_) { name = name };
            color.a = alpha;
            m.color = color;
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", smoothness);
            if (tex != null) m.mainTexture = tex;
            if (alpha < 1f && m.HasProperty("_Mode"))
            {
                // Standard shader in modalità "Transparent"
                m.SetFloat("_Mode", 3);
                m.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
                m.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
                m.SetInt("_ZWrite", 0);
                m.DisableKeyword("_ALPHATEST_ON");
                m.EnableKeyword("_ALPHABLEND_ON");
                m.renderQueue = 3000;
            }
            m_cache[name] = m;
            return m;
        }

        static Color C(int r, int g, int b) => new Color(r / 255f, g / 255f, b / 255f);

        // ---- palette ----
        public Material TerraRossa => Get("terra_rossa", Color.white, 0.05f, NoiseTexture("terra", C(150, 78, 48), C(118, 60, 38), 6f));
        public Material Asfalto => Get("asfalto", Color.white, 0.2f, NoiseTexture("asfalto", C(58, 58, 60), C(44, 44, 46), 30f));
        public Material Sterrato => Get("sterrato", C(176, 140, 100));
        public Material Basolato => Get("basolato", Color.white, 0.15f, NoiseTexture("basolato", C(206, 190, 160), C(180, 163, 133), 18f));
        public Material Prato => Get("prato", Color.white, 0.05f, NoiseTexture("prato", C(112, 128, 70), C(90, 105, 55), 20f));
        public Material Pietrisco => Get("pietrisco", C(130, 122, 112));
        public Material Mare => Get("mare", C(18, 120, 150), 0.9f, null, 0.85f);
        public Material Fondale => Get("fondale", C(200, 190, 150));
        public Material Calce => Get("calce", C(240, 236, 226));         // case bianche a calce
        public Material Panna => Get("panna", C(232, 220, 196));
        public Material Ocra => Get("ocra", C(222, 196, 150));
        public Material PietraLeccese => Get("pietra_leccese", C(226, 190, 128)); // barocco leccese, caldo e dorato
        public Material Tufo => Get("tufo", C(205, 175, 125));
        /// <summary>Muretti a secco e pajare: texture di pietre (Tools/genera_texture.py) se c'è, altrimenti colore pieno.</summary>
        public Material PietraSecca => PietraSeccaTinta("pietra_secca", Color.white);

        public Material PietraSeccaTinta(string name, Color tint)
        {
            var tex = Resources.Load<Texture2D>("Salento/Textures/muretto");
            if (tex == null) return Get(name, tint == Color.white ? C(170, 160, 140) : tint);
            // la texture ha già i suoi colori: il colore dell'oggetto la schiarisce/scurisce appena
            float l = tint == Color.white ? 1f : Mathf.Clamp(tint.grayscale / 0.62f, 0.8f, 1.15f);
            return Get(name + "_tex", new Color(l, l, l), 0.05f, tex);
        }
        public Material Lastrico => Get("lastrico", C(190, 185, 175));    // terrazze piane
        public Material Infisso => Get("infisso", C(60, 100, 90));       // porte e persiane verdi
        public Material Tenda => Get("tenda", C(170, 40, 40));            // tende dei negozi
        public Material Tronco => Get("tronco", C(95, 80, 62));
        public Material Ulivo => Get("ulivo", C(110, 125, 80));           // chioma argentata
        public Material UlivoSecco => Get("ulivo_secco", C(150, 140, 120)); // ulivi colpiti dalla Xylella
        public Material Pino => Get("pino", C(55, 90, 50));
        public Material Ferro => Get("ferro", C(70, 70, 75), 0.5f);
        public Material Legno => Get("legno", C(130, 95, 60));
        public Material Faro => Get("faro_bianco", C(245, 245, 245), 0.4f);
        public Material Vetro => Get("vetro", C(200, 230, 255), 0.95f, null, 0.6f);
        public Material Marker => Get("marker", new Color(1f, 0.85f, 0.1f), 0.5f, null, 0.45f);

        public Material[] CaseColori => new[] { Calce, Calce, Calce, Panna, Ocra, Lastrico };

        readonly Dictionary<string, Texture2D> m_textures = new Dictionary<string, Texture2D>();

        Texture2D NoiseTexture(string key, Color a, Color b, float freq)
        {
            if (m_textures.TryGetValue(key, out var t)) return t;
            const int size = 128;
            t = new Texture2D(size, size, TextureFormat.RGB24, true) { name = key, wrapMode = TextureWrapMode.Repeat };
            var px = new Color[size * size];
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                // rumore periodico (seamless) sommando due ottave
                float u = (float)x / size, v = (float)y / size;
                float n = 0.65f * Mathf.PerlinNoise(Mathf.Sin(u * Mathf.PI * 2) * freq * 0.15f + 10, Mathf.Sin(v * Mathf.PI * 2) * freq * 0.15f + 10)
                        + 0.35f * Mathf.PerlinNoise(u * freq, v * freq);
                n += (Random.value - 0.5f) * 0.12f;
                px[y * size + x] = Color.Lerp(a, b, Mathf.Clamp01(n));
            }
            t.SetPixels(px);
            t.Apply(true);
            m_textures[key] = t;
            return t;
        }
    }
}
