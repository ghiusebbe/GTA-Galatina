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
        /// <summary>Materiali diversi del terreno (la coltura è terra rossa come il resto).</summary>
        public const int Strati = 6;

        static byte[] s_b;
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

        /// <summary>Strato (materiale) del terreno per una classe: 0 terra rossa, poi incolto, sottobosco, macchia, sabbia, roccia.</summary>
        public static int Strato(int classe) => classe <= Coltura ? 0 : classe - 1;
    }
}
