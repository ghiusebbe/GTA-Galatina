using System;
using System.Collections.Generic;

namespace Salento.Missions
{
    /// <summary>
    /// Le regole del patrunu, il gioco delle puteche: con la primiera si diventa patrunu e sutta, poi i due decidono a chi va ogni
    /// bicchiere di mieru. È la versione salentina (Fondazione Terra d'Otranto, vocabolario di Scorrano): il patrunu offre, il sutta
    /// dice «quistu passa» o fa una controfferta, e chi non vuole più trattare il bicchiere se lo beve. Chi non beve mai resta
    /// all'urmu, chi beve troppo crolla. Niente squadre. Solo conti: niente Unity e niente disegno, che stanno in TavoloPatrunu.
    /// Le carte sono numeri come in Briscola.cs. Chi: 0 = il giocatore, poi in senso antiorario.
    /// </summary>
    public class Patrunu
    {
        public const int Posti = 4, Mani = 4, Bicchieri = 4;
        const int UltimoGiro = 3;                     // offerta, controfferta, controfferta, e poi o passa o beve chi rifiuta
        static readonly int[] s_primiera = { 16, 12, 13, 14, 15, 18, 21, 10, 10, 10 };

        public static int Primiera(int carta) => s_primiera[carta % 10];

        /// <summary>Le dieci carte di ognuno in questa mano.</summary>
        public readonly List<int>[] mano = { new List<int>(10), new List<int>(10), new List<int>(10), new List<int>(10) };
        /// <summary>La carta migliore di ogni seme, -1 se il seme gli manca: [chi, seme].</summary>
        public readonly int[,] fila = new int[Posti, 4];
        public readonly int[] punti = new int[Posti], bevuti = new int[Posti];
        /// <summary>Da 0 a 1: a 1 crolla sul tavolo.</summary>
        public readonly float[] ebbrezza = new float[Posti];
        /// <summary>Quanti bicchieri regge ognuno, quanto gioca bene (da 0 a 1) e quanta voglia ha di bere.</summary>
        public readonly float[] regge = new float[Posti], bravura = new float[Posti], sete = new float[Posti];

        public int Capo { get; private set; } = -1;
        public int Sutta { get; private set; } = -1;
        public int Mazziere { get; private set; }
        /// <summary>Quante mani si sono già date.</summary>
        public int Mano { get; private set; }
        /// <summary>I bicchieri già assegnati in questa mano.</summary>
        public int Assegnati { get; private set; }
        /// <summary>Chi deve parlare, e a chi è offerto il bicchiere (-1 = ancora a nessuno).</summary>
        public int Tocca { get; private set; } = -1;
        public int Offerto { get; private set; } = -1;
        public int Giro { get; private set; }

        readonly bool[] m_scartati = new bool[Posti];          // nomi già rifiutati per questo bicchiere
        readonly float[,] m_rancore = new float[Posti, Posti];  // [chi, verso chi]: sotto zero è gratitudine
        readonly Random m_caso;

        public Patrunu(int mazziere, Random caso)
        {
            m_caso = caso;
            Mazziere = mazziere;
        }

        public bool Crollato(int chi) => ebbrezza[chi] >= 1f;
        public int InPiedi { get { int n = 0; for (int i = 0; i < Posti; i++) if (!Crollato(i)) n++; return n; } }
        /// <summary>La mano finisce coi bicchieri, o se crolla uno dei due che comandano.</summary>
        public bool ManoFinita => Assegnati >= Bicchieri || Crollato(Capo) || Crollato(Sutta);
        /// <summary>La serata finisce dopo l'ultima mano, o quando sono rimasti svegli in due.</summary>
        public bool Finita => InPiedi <= 2 || (Mano >= Mani && ManoFinita);
        /// <summary>Chi si divide la posta: ha bevuto almeno una volta ed è ancora sveglio.</summary>
        public bool Vince(int chi) => !Crollato(chi) && bevuti[chi] > 0;
        public int Vincitori { get { int n = 0; for (int i = 0; i < Posti; i++) if (Vince(i)) n++; return n; } }

        // ------------------------------------------------------------------ le carte

        /// <summary>Si danno tutte le carte a chi è sveglio e si vede chi comanda. A pari primiera vince chi viene prima dopo il mazziere.</summary>
        public void Dai()
        {
            if (Mano > 0) Mazziere = Prossimo(Mazziere);
            Mano++;
            Assegnati = 0;
            var mazzo = new int[40];
            for (int i = 0; i < 40; i++) mazzo[i] = i;
            for (int i = 39; i > 0; i--) { int j = m_caso.Next(i + 1); (mazzo[i], mazzo[j]) = (mazzo[j], mazzo[i]); }
            int c = 0;
            for (int i = 0; i < Posti; i++)
            {
                mano[i].Clear();
                punti[i] = 0;
                for (int s = 0; s < 4; s++) fila[i, s] = -1;
                if (Crollato(i)) continue;
                for (int k = 0; k < 10; k++) mano[i].Add(mazzo[c++]);
                mano[i].Sort();
                foreach (int carta in mano[i])
                {
                    int s = carta / 10;
                    if (fila[i, s] < 0 || Primiera(carta) > Primiera(fila[i, s])) fila[i, s] = carta;
                }
                for (int s = 0; s < 4; s++) if (fila[i, s] >= 0) punti[i] += Primiera(fila[i, s]);
            }
            Capo = Migliore(-1);
            Sutta = Migliore(Capo);
            Apri();
        }

        int Prossimo(int chi)
        {
            do chi = (chi + 1) % Posti; while (Crollato(chi));
            return chi;
        }

        int Migliore(int tranne)
        {
            int m = -1;
            for (int k = 1; k <= Posti; k++)
            {
                int i = (Mazziere + k) % Posti;
                if (i != tranne && !Crollato(i) && (m < 0 || punti[i] > punti[m])) m = i;
            }
            return m;
        }

        // ------------------------------------------------------------------ un bicchiere

        void Apri()
        {
            Tocca = Capo;
            Offerto = -1;
            Giro = 0;
            Array.Clear(m_scartati, 0, Posti);
        }

        /// <summary>Tocca può dire questo nome? Il suo sempre (beve lui, senza chiedere a nessuno); gli altri se non sono già stati rifiutati.</summary>
        public bool Puo(int chi) => !Crollato(chi) && (chi == Tocca || chi == Offerto || (Giro < UltimoGiro && !m_scartati[chi]));

        /// <summary>Tocca dice un nome: il proprio = beve lui; quello offerto = «quistu passa»; un altro = l'offerta, o la controfferta.</summary>
        /// <returns>Chi beve, o -1 se adesso deve rispondere l'altro.</returns>
        public int Dici(int chi)
        {
            if (chi == Tocca || chi == Offerto) return chi;
            if (Offerto >= 0) m_scartati[Offerto] = true;
            if (Offerto >= 0 && bevuti[Offerto] == 0) Rancore(Offerto, Tocca, 0.25f);      // lo voleva, e gliel'hanno negato
            Offerto = chi;
            Tocca = Tocca == Capo ? Sutta : Capo;
            Giro++;
            return -1;
        }

        /// <summary>Il bicchiere è bevuto. Vero se chi l'ha bevuto è crollato.</summary>
        public bool Beve(int chi)
        {
            for (int i = 0; i < 2; i++)
            {
                int chiHaDeciso = i == 0 ? Capo : Sutta;
                if (chiHaDeciso == chi) continue;
                Rancore(chi, chiHaDeciso, bevuti[chi] == 0 ? -0.35f : ebbrezza[chi] > 0.45f ? 0.3f : 0.05f);
            }
            bevuti[chi]++;
            Assegnati++;
            ebbrezza[chi] = Math.Min(1f, ebbrezza[chi] + 1f / regge[chi]);
            if (ebbrezza[chi] > 0.995f) ebbrezza[chi] = 1f;
            if (!ManoFinita) Apri();
            return Crollato(chi);
        }

        void Rancore(int chi, int verso, float quanto) => m_rancore[chi, verso] = Math.Max(-1f, Math.Min(1f, m_rancore[chi, verso] * 0.9f + quanto));

        // ------------------------------------------------------------------ come ragionano gli altri

        /// <summary>Quanto conviene a chi che beva k: non restare all'urmu, non crollare, e che crollino o restino a secco gli altri.</summary>
        float Conviene(int chi, int k)
        {
            float dopo = ebbrezza[k] + 1f / regge[k], tardi = (Mano - 1 + Assegnati / (float)Bicchieri) / Mani;      // da 0 a 1 nella serata
            if (k == chi)
            {
                if (dopo >= 0.995f) return -4f;
                return bevuti[k] == 0 ? 0.3f + tardi * 1.6f : sete[k] * 0.35f - dopo * dopo * 1.7f;
            }
            float v = dopo >= 0.995f ? 1.4f : dopo * dopo * 0.55f;
            if (bevuti[k] == 0) v -= 0.1f + tardi * 0.8f;
            return v + m_rancore[chi, k] * 0.6f;
        }

        /// <summary>Come va a finire se si continua a trattare da qui, per ognuno dei due: guardano avanti fino in fondo.</summary>
        int Finisce(int tocca, int offerto, int giro, int scartati, out int detto)
        {
            detto = tocca;
            int beve = tocca;
            float meglio = Conviene(tocca, tocca);
            int altro = tocca == Capo ? Sutta : Capo;
            for (int k = 0; k < Posti; k++)
            {
                if (k == tocca || Crollato(k)) continue;
                int esito;
                if (k == offerto) esito = k;
                else if (giro < UltimoGiro && (scartati & (1 << k)) == 0)
                    esito = Finisce(altro, k, giro + 1, offerto >= 0 ? scartati | (1 << offerto) : scartati, out _);
                else continue;
                float v = Conviene(tocca, esito) + (k == offerto ? 0.03f : 0f);      // a parità di tutto, meglio non litigare
                if (v > meglio) { meglio = v; detto = k; beve = esito; }
            }
            return beve;
        }

        /// <summary>Che cosa dice chi deve parlare. Chi è meno bravo, o ha già bevuto parecchio, ogni tanto parla a caso.</summary>
        public int Pensa()
        {
            int scartati = 0;
            for (int i = 0; i < Posti; i++) if (m_scartati[i]) scartati |= 1 << i;
            Finisce(Tocca, Offerto, Giro, scartati, out int detto);
            if (m_caso.NextDouble() < (1f - bravura[Tocca]) * 0.6f + ebbrezza[Tocca] * 0.3f)
            {
                int k = m_caso.Next(Posti);
                // a caso, ma non fino a crollare da solo
                if (Puo(k) && (k != Tocca || ebbrezza[k] + 1f / regge[k] < 0.8f)) detto = k;
            }
            return detto;
        }
    }
}
