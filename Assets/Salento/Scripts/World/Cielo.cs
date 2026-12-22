using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Il cielo (shader Salento/Cielo): azzurro sfumato, nuvole di bel tempo, veli, coltre, sole, luna e stelle.
    /// Lo guida SalentoAtmosphere a ogni fotogramma con l'ora e il meteo. All'orizzonte ha il colore della nebbia,
    /// così quello che sta lontano sfuma nel cielo invece di essere tagliato.
    /// </summary>
    public static class Cielo
    {
        static readonly int Alto = Shader.PropertyToID("_CieloAlto"), Mezzo = Shader.PropertyToID("_CieloMezzo"),
            Basso = Shader.PropertyToID("_CieloBasso"), Bagliore = Shader.PropertyToID("_CieloBagliore"),
            Luce = Shader.PropertyToID("_CieloLuce"), Ombra = Shader.PropertyToID("_CieloOmbra"),
            Sole = Shader.PropertyToID("_CieloSole"), Luna = Shader.PropertyToID("_CieloLuna"), Vento = Shader.PropertyToID("_CieloVento");

        static Material s_mat;
        static bool s_provato;

        /// <summary>Che tempo fa e che ora è: tutti da 0 a 1, tranne l'altezza del sole in gradi.</summary>
        public struct Tempo
        {
            public float giorno, tramonto, altezzaSole, scirocco, nuvoloso, temporale, lampo;
            public Vector3 versoSole, versoLuna;
            public Color nebbia;
        }

        static Material Materiale()
        {
            if (s_mat != null || s_provato) return s_mat;
            s_provato = true;
            var sh = Resources.Load<Shader>("Salento/Cielo");
            if (sh == null) return null;
            s_mat = new Material(sh) { name = "Cielo", hideFlags = HideFlags.HideAndDontSave };
            var nuvole = Resources.Load<Texture2D>("Salento/Textures/nuvole");
            s_mat.SetTexture("_Nuvole", nuvole);
            Shader.SetGlobalTexture("_CieloNuvole", nuvole);         // le riflette il mare
            s_mat.SetTexture("_Velo", Resources.Load<Texture2D>("Salento/Textures/velo"));
            return s_mat;
        }

        public static void Imposta(Camera cam, Tempo t)
        {
            var mat = Materiale();
            cam.backgroundColor = t.nebbia;
            if (mat == null) { cam.clearFlags = CameraClearFlags.SolidColor; return; }
            cam.clearFlags = CameraClearFlags.Skybox;
            if (RenderSettings.skybox != mat) RenderSettings.skybox = mat;

            float coperto = Mathf.Clamp01(t.nuvoloso * 0.85f + t.temporale);

            // azzurro di giorno, viola e rosa al tramonto, blu notte
            Color alto = Color.Lerp(new Color(0.015f, 0.025f, 0.075f), new Color(0.16f, 0.38f, 0.74f), t.giorno);
            Color mezzo = Color.Lerp(new Color(0.035f, 0.050f, 0.115f), new Color(0.38f, 0.61f, 0.87f), t.giorno);
            alto = Color.Lerp(alto, new Color(0.22f, 0.27f, 0.50f), t.tramonto * 0.70f);
            mezzo = Color.Lerp(mezzo, new Color(0.70f, 0.48f, 0.48f), t.tramonto * 0.65f);

            // le nuvole prendono il colore del sole
            Color luce = Color.Lerp(new Color(0.13f, 0.15f, 0.24f), new Color(1.00f, 0.99f, 0.96f), t.giorno);
            Color ombra = Color.Lerp(new Color(0.045f, 0.055f, 0.105f), new Color(0.60f, 0.67f, 0.79f), t.giorno);
            luce = Color.Lerp(luce, new Color(1.00f, 0.70f, 0.46f), t.tramonto * 0.80f);
            ombra = Color.Lerp(ombra, new Color(0.45f, 0.33f, 0.43f), t.tramonto * 0.75f);

            // scirocco: aria lattiginosa e gialla di sabbia; coperto e temporale: grigio
            float sabbia = t.scirocco * t.giorno;
            alto = Color.Lerp(alto, new Color(0.50f, 0.58f, 0.64f), sabbia * 0.65f);
            mezzo = Color.Lerp(mezzo, new Color(0.78f, 0.74f, 0.64f), sabbia * 0.70f);
            luce = Color.Lerp(luce, new Color(0.96f, 0.90f, 0.78f), sabbia * 0.70f);
            ombra = Color.Lerp(ombra, new Color(0.74f, 0.69f, 0.60f), sabbia * 0.70f);
            float k = Mathf.Lerp(0.16f, 1f, t.giorno);
            Color chiaro = Color.Lerp(new Color(0.80f, 0.82f, 0.85f), new Color(0.46f, 0.50f, 0.56f), t.temporale) * k;
            Color scuro = Color.Lerp(new Color(0.50f, 0.54f, 0.60f), new Color(0.17f, 0.20f, 0.26f), t.temporale) * k;
            luce = Color.Lerp(luce, chiaro, coperto * 0.85f);
            ombra = Color.Lerp(ombra, scuro, coperto * 0.85f);
            alto = Color.Lerp(alto, scuro, coperto * 0.60f);
            mezzo = Color.Lerp(mezzo, chiaro, coperto * 0.45f);
            Color lampo = Color.white * (t.lampo * 0.45f);

            Color bagliore = Color.Lerp(new Color(1.00f, 0.50f, 0.20f), new Color(1.00f, 0.93f, 0.76f), Mathf.Clamp01(t.altezzaSole / 26f));
            float forza = Mathf.Lerp(0.55f, 1.0f, t.tramonto) * Mathf.Clamp01((t.altezzaSole + 12f) / 12f) * (1f - coperto * 0.85f) * (1f - sabbia * 0.25f);
            float sole = Mathf.Clamp01((t.altezzaSole + 2f) / 3f) * (1f - coperto) * (1f - sabbia * 0.45f);
            float stelle = Mathf.Clamp01((-t.altezzaSole - 4f) / 12f) * (1f - coperto) * (1f - t.scirocco * 0.5f);
            float luna = Mathf.Clamp01((-t.altezzaSole - 5f) / 8f) * (1f - coperto * 0.9f);

            Shader.SetGlobalVector(Alto, ConW(alto + lampo * 0.5f, stelle));
            Shader.SetGlobalVector(Mezzo, ConW(mezzo + lampo, 1f));
            Shader.SetGlobalVector(Basso, ConW(t.nebbia, 1f));
            Shader.SetGlobalVector(Bagliore, ConW(bagliore, forza));
            Shader.SetGlobalVector(Luce, ConW(luce + lampo, Mathf.Clamp01(0.96f - sabbia * 0.40f - t.temporale * 0.5f)));
            Shader.SetGlobalVector(Ombra, ConW(ombra + lampo, Mathf.Clamp01(t.nuvoloso * 0.74f + t.temporale)));
            Shader.SetGlobalVector(Sole, ConW(t.versoSole, sole));
            Shader.SetGlobalVector(Luna, ConW(t.versoLuna, luna));
            // il vento: il giro d'orizzonte in tre quarti d'ora, i veli in alto un po' più svelti
            float ora = Time.time;
            Shader.SetGlobalVector(Vento, new Vector4(Mathf.Repeat(ora / 2700f, 1f), Mathf.Repeat(ora / 900f, 1f), Mathf.Repeat(ora / 1500f, 1f),
                Mathf.Lerp(0.30f, 0.55f, Mathf.Max(t.tramonto, sabbia)) * Mathf.Lerp(0.25f, 1f, t.giorno)));
        }

        static Vector4 ConW(Color c, float w) => new Vector4(c.r, c.g, c.b, w);
        static Vector4 ConW(Vector3 v, float w) => new Vector4(v.x, v.y, v.z, w);
    }
}
