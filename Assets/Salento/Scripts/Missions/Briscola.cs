using System;
using System.Collections.Generic;

namespace Salento.Missions
{
    /// <summary>
    /// Le regole della briscola in due e come gioca l'avversario. Solo conti: niente Unity e niente disegno, che stanno in
    /// TavoloBriscola. Le carte sono numeri da 0 a 39, semi in fila (Denari, Coppe, Spade, Bastoni) e dentro il seme dall'asso al re,
    /// lo stesso ordine del foglio Carte/carte.png. Chi: 0 = il giocatore, 1 = l'avversario.
    /// </summary>
    public class Briscola
    {
        static readonly int[] s_punti = { 11, 0, 10, 0, 0, 0, 0, 2, 3, 4 };
        static readonly int[] s_forza = { 9, 0, 8, 1, 2, 3, 4, 5, 6, 7 };

        public static int Seme(int carta) => carta / 10;
        public static int Punti(int carta) => s_punti[carta % 10];
        static int Forza(int carta) => s_forza[carta % 10];

        /// <summary>Il mazzo da pescare: si pesca dalla fine, e l'ultima (la 0) è la briscola scoperta.</summary>
        public readonly List<int> mazzo = new List<int>(40);
        public readonly List<int>[] mano = { new List<int>(3), new List<int>(3) };
        /// <summary>La carta calata da ognuno in questa mano, -1 se non ha ancora calato.</summary>
        public readonly int[] terra = { -1, -1 };
        public readonly int[] punti = new int[2];
        public int ScopertaBriscola { get; }
        /// <summary>Chi cala per primo in questa mano.</summary>
        public int Primo { get; private set; }

        readonly Random m_caso;
        readonly bool[] m_viste = new bool[40];      // quelle passate dal tavolo: un giocatore attento se le ricorda

        public Briscola(int primo, Random caso)
        {
            m_caso = caso;
            Primo = primo;
            for (int i = 0; i < 40; i++) mazzo.Add(i);
            for (int i = 39; i > 0; i--)
            {
                int j = caso.Next(i + 1);
                (mazzo[i], mazzo[j]) = (mazzo[j], mazzo[i]);
            }
            for (int i = 0; i < 6; i++) mano[(primo + i) % 2].Add(Prendi());
            ScopertaBriscola = mazzo[0];
            m_viste[ScopertaBriscola] = true;
        }

        int Prendi()
        {
            int c = mazzo[mazzo.Count - 1];
            mazzo.RemoveAt(mazzo.Count - 1);
            return c;
        }

        bool Atout(int carta) => Seme(carta) == Seme(ScopertaBriscola);

        /// <summary>A chi tocca calare; -1 se hanno calato tutti e due e la presa è da raccogliere, o se la partita è finita.</summary>
        public int Turno => Finita || (terra[0] >= 0 && terra[1] >= 0) ? -1 : terra[Primo] < 0 ? Primo : 1 - Primo;
        public bool Finita => mano[0].Count == 0 && mano[1].Count == 0 && terra[0] < 0 && terra[1] < 0;

        /// <summary>Vero se la seconda carta calata prende la prima.</summary>
        bool Supera(int prima, int seconda) =>
            Seme(prima) == Seme(seconda) ? Forza(seconda) > Forza(prima) : Atout(seconda);

        public int Cala(int chi, int quale)
        {
            int c = mano[chi][quale];
            mano[chi].RemoveAt(quale);
            terra[chi] = c;
            m_viste[c] = true;
            return c;
        }

        /// <summary>Chi prende le due carte in terra: gli si segnano i punti e la prossima mano la apre lui.</summary>
        public int Raccogli(out int valgono)
        {
            int prima = terra[Primo], seconda = terra[1 - Primo];
            int chi = Supera(prima, seconda) ? 1 - Primo : Primo;
            valgono = Punti(prima) + Punti(seconda);
            punti[chi] += valgono;
            terra[0] = terra[1] = -1;
            Primo = chi;
            return chi;
        }

        /// <summary>Una carta a testa dal mazzo, per primo chi ha preso. Falso se il mazzo è finito.</summary>
        public bool Pesca()
        {
            if (mazzo.Count < 2) return false;
            mano[Primo].Add(Prendi());
            mano[1 - Primo].Add(Prendi());
            return true;
        }

        // ------------------------------------------------------------------ come gioca l'avversario

        /// <summary>Che carta della sua mano cala 'chi'. Guarda solo quello che vedrebbe un giocatore vero: le sue carte, il tavolo e
        /// quelle già passate. bravura (0-1): quante volte ragiona invece di calare d'istinto la più bassa.</summary>
        public int Scegli(int chi, float bravura)
        {
            var m = mano[chi];
            if (m.Count == 1) return 0;
            bool attento = m_caso.NextDouble() < bravura;
            // a mazzo finito le carte dell'altro si sanno per esclusione: chi è attento gioca le ultime mani senza sbagliare
            if (attento && mazzo.Count == 0)
            {
                int altra = terra[1 - chi];
                Migliore(m, mano[1 - chi], altra, out int k);
                return k;
            }
            int meglio = 0;
            float voto = float.MinValue;
            for (int i = 0; i < m.Count; i++)
            {
                float v = terra[1 - chi] >= 0 ? VotoRisposta(m[i], terra[1 - chi]) : VotoPrima(chi, m[i]);
                if (!attento) v = -Punti(m[i]) - (Atout(m[i]) ? 6f : 0f) - Forza(m[i]) * 0.1f;
                if (v > voto) { voto = v; meglio = i; }
            }
            return meglio;
        }

        /// <summary>Quanto dispiace consumare una briscola: serve più avanti, tanto più se è alta.</summary>
        float Consumo(int c) => Atout(c) ? 2f + Forza(c) * 0.6f : 0f;

        float VotoRisposta(int mia, int sua)
        {
            float valgono = Punti(mia) + Punti(sua);
            return Supera(sua, mia) ? valgono - Consumo(mia) - 1f : -valgono - Consumo(mia) - Forza(mia) * 0.05f;
        }

        /// <summary>Aprire la mano: si rischia quello che si cala, in proporzione a quante carte che non si sono viste lo prenderebbero.</summary>
        float VotoPrima(int chi, int mia)
        {
            int nascoste = 0, prendono = 0;
            for (int c = 0; c < 40; c++)
            {
                if (m_viste[c] && !(c == ScopertaBriscola && mano[1 - chi].Contains(c)) || mano[chi].Contains(c)) continue;
                nascoste++;
                if (Supera(mia, c)) prendono++;
            }
            float una = nascoste > 0 ? prendono / (float)nascoste : 0f;
            float almenoUna = 1f - (float)Math.Pow(1f - una, mano[1 - chi].Count);
            // chi risponde prende volentieri i punti e lascia andare le scartine
            float rischio = almenoUna * (Punti(mia) >= 10 ? 1f : 0.6f);
            return Punti(mia) * (1f - 2f * rischio) - Consumo(mia) - Forza(mia) * 0.05f;
        }

        /// <summary>Ultime tre mani, tutte le possibilità: la differenza di punti migliore per chi deve calare e con quale carta.
        /// altra = quella già in terra, -1 se si apre.</summary>
        int Migliore(List<int> mie, List<int> sue, int altra, out int quale)
        {
            quale = 0;
            if (mie.Count == 0) return 0;
            int meglio = int.MinValue;
            for (int i = 0; i < mie.Count; i++)
            {
                int c = mie[i], v;
                mie.RemoveAt(i);
                if (altra < 0) v = -Migliore(sue, mie, c, out _);
                else
                {
                    bool prendo = Supera(altra, c);
                    int valgono = Punti(c) + Punti(altra);
                    v = prendo ? valgono + Migliore(mie, sue, -1, out _) : -valgono - Migliore(sue, mie, -1, out _);
                }
                mie.Insert(i, c);
                if (v > meglio) { meglio = v; quale = i; }
            }
            return meglio;
        }
    }
}
