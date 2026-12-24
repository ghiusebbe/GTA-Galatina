using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Le scelte di chi gioca (menu di pausa, scheda Opzioni): volumi, mouse, levetta, scossa, nitidezza. Sono numeri interi, tenuti nelle
    /// PlayerPrefs a parte dal salvataggio: ricominciando la partita restano. Chi le usa chiede il valore già pronto
    /// (<see cref="Radio"/>, <see cref="Mouse"/>...) quando gli serve, così un cambio vale subito.
    /// </summary>
    public static class Opzioni
    {
        public enum Voce { Generale, Radio, Effetti, Ambiente, Mouse, Levetta, Contrario, Scossa, Nitidezza }

        static readonly (string chiave, int minimo, int massimo, int partenza)[] s_voci =
        {
            ("opz_generale", 0, 10, 10), ("opz_radio", 0, 10, 7), ("opz_effetti", 0, 10, 7), ("opz_ambiente", 0, 10, 7),
            ("opz_mouse", 1, 10, 5), ("opz_levetta", 1, 10, 5), ("opz_contrario", 0, 1, 0), ("opz_scossa", 0, 2, 2), ("opz_nitidezza", 0, 2, 1),
        };
        static int[] s_scelte;

        public static int Minimo(Voce v) => s_voci[(int)v].minimo;
        public static int Massimo(Voce v) => s_voci[(int)v].massimo;

        public static int Scelta(Voce v)
        {
            if (s_scelte == null)
            {
                s_scelte = new int[s_voci.Length];
                for (int i = 0; i < s_voci.Length; i++)
                    s_scelte[i] = Mathf.Clamp(PlayerPrefs.GetInt(s_voci[i].chiave, s_voci[i].partenza), s_voci[i].minimo, s_voci[i].massimo);
            }
            return s_scelte[(int)v];
        }

        /// <summary>Cambia una scelta e la tiene da parte (su disco ci va con PlayerPrefs.Save, quando si chiude la pausa).</summary>
        public static void Cambia(Voce v, int valore)
        {
            valore = Mathf.Clamp(valore, Minimo(v), Massimo(v));
            if (valore == Scelta(v)) return;
            s_scelte[(int)v] = valore;
            PlayerPrefs.SetInt(s_voci[(int)v].chiave, valore);
            Applica();
        }

        /// <summary>Tutto come alla prima partita.</summary>
        public static void Rimetti()
        {
            for (int i = 0; i < s_voci.Length; i++) Cambia((Voce)i, s_voci[i].partenza);
        }

        /// <summary>Il volume generale vale per ogni suono: lo tiene l'orecchio del gioco. Si chiama anche all'avvio.</summary>
        public static void Applica() => AudioListener.volume = Forza(Voce.Generale);

        /// <summary>Quanto si moltiplica un volume: 1 al valore di partenza. Al quadrato, perché l'orecchio senta passi uguali.</summary>
        static float Forza(Voce v)
        {
            float k = Scelta(v) / (float)s_voci[(int)v].partenza;
            return k * k;
        }

        public static float Radio => Forza(Voce.Radio);
        public static float Effetti => Forza(Voce.Effetti);
        public static float Ambiente => Forza(Voce.Ambiente);

        /// <summary>Velocità della visuale: 1 al valore di partenza, il doppio ogni due tacche e mezza.</summary>
        public static float Mouse => Mathf.Pow(2f, (Scelta(Voce.Mouse) - 5) / 2.5f);
        public static float Levetta => Mathf.Pow(2f, (Scelta(Voce.Levetta) - 5) / 2.5f);
        /// <summary>-1 se chi gioca vuole su e giù al contrario, se no 1.</summary>
        public static float Verticale => Scelta(Voce.Contrario) == 1 ? -1f : 1f;
        /// <summary>Quanto si sentono rinculo e scossa della visuale: 1 normale, 0 spenti.</summary>
        public static float Scossa => Scelta(Voce.Scossa) * 0.5f;
        /// <summary>Righe del mondo rispetto a quelle di PsxLook: 480 come sulla PS2, 720, 1080.</summary>
        public static float Nitidezza => Scelta(Voce.Nitidezza) == 0 ? 2f / 3f : Scelta(Voce.Nitidezza) == 1 ? 1f : 1.5f;
    }
}
