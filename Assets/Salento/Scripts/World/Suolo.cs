using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Uso del suolo vero del Salento (Resources/Salento/suolo.bytes, da Tools/genera_suolo.py): una classe per
    /// nodo, sulla stessa griglia del rilievo. Decide il colore della terra e che cosa ci cresce sopra.
    /// </summary>
    public static class Suolo
    {
        public const int Terra = 0, Coltura = 1, Incolto = 2, Pineta = 3, Macchia = 4, Spiaggia = 5, Roccia = 6;

        static byte[] s_b;
        static Texture2D s_mappa;
        static int s_nx, s_nz;
        static float s_x0, s_z0, s_inv;
        static bool s_cercato;

        public static bool Caricato { get { Carica(); return s_b != null; } }

        static void Carica()
        {
            if (s_cercato) return;
            s_cercato = true;
            var ta = Resources.Load<TextAsset>("Salento/suolo");
            if (ta == null) { Debug.LogWarning("[Salento] suolo.bytes non trovato: campagna senza uso del suolo (Tools/genera_suolo.py)"); return; }
            byte[] b = ta.bytes;
            if (b.Length < 24 || b[0] != 'S' || b[1] != 'U' || b[2] != 'O' || b[3] != '1') { Debug.LogWarning("[Salento] suolo.bytes non valido"); return; }
            s_nx = System.BitConverter.ToInt32(b, 4); s_nz = System.BitConverter.ToInt32(b, 8);
            if (s_nx < 2 || s_nz < 2 || b.Length < 24 + s_nx * s_nz) { Debug.LogWarning("[Salento] suolo.bytes troncato"); return; }
            s_x0 = System.BitConverter.ToSingle(b, 12);
            s_z0 = System.BitConverter.ToSingle(b, 16);
            s_inv = 1f / System.BitConverter.ToSingle(b, 20);
            s_b = b;
        }

        /// <summary>Classe del suolo nel punto (il nodo più vicino); Terra fuori dalla griglia o senza dati.</summary>
        public static int Classe(float x, float z)
        {
            Carica();
            if (s_b == null) return Terra;
            int ix = Mathf.RoundToInt((x - s_x0) * s_inv), iz = Mathf.RoundToInt((z - s_z0) * s_inv);
            if (ix < 0 || iz < 0 || ix >= s_nx || iz >= s_nz) return Terra;
            return s_b[24 + iz * s_nx + ix];
        }

        /// <summary>
        /// Passa allo shader Salento/Terreno la mappa dei suoli (un texel per nodo, letta con il filtro bilineare:
        /// i passaggi fra un suolo e l'altro sono sfumati): R incolto, G sottobosco, B sabbia, A roccia.
        /// </summary>
        public static void ImpostaMappa()
        {
            Carica();
            if (s_b == null) { Shader.SetGlobalTexture("_SalentoSuolo", Texture2D.blackTexture); return; }
            var px = new Color32[s_nx * s_nz];
            for (int i = 0; i < px.Length; i++)
            {
                switch (s_b[24 + i])
                {
                    case Incolto: px[i] = new Color32(255, 0, 0, 0); break;
                    case Pineta: px[i] = new Color32(0, 255, 0, 0); break;
                    case Macchia: px[i] = new Color32(140, 115, 0, 0); break;
                    case Spiaggia: px[i] = new Color32(0, 0, 255, 0); break;
                    case Roccia: px[i] = new Color32(0, 0, 0, 255); break;
                }
            }
            var t = new Texture2D(s_nx, s_nz, TextureFormat.RGBA32, false, true) { name = "mappa_suolo", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            t.SetPixels32(px);
            t.Apply(false, true);
            float cella = 1f / s_inv;
            s_mappa = t;   // tenuta: Resources.UnloadUnusedAssets butta le texture che conosce solo lo shader
            Shader.SetGlobalTexture("_SalentoSuolo", t);
            // i nodi stanno al centro dei texel
            Shader.SetGlobalVector("_SalentoSuoloRect", new Vector4(s_x0 - cella * 0.5f, s_z0 - cella * 0.5f, s_inv / s_nx, s_inv / s_nz));
        }
    }
}
