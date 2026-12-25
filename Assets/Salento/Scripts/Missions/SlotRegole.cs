using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le regole della slot "La Taranta d'Oro", da slot.json: simboli, premi, probabilità, ordine sui rulli e puntate. Le usano la
    /// macchina vera (SlotTaranta) e la scheda del pannello, quello che si apre nelle missioni.
    /// </summary>
    [Serializable]
    public class SlotRegole
    {
        [Serializable] public class Simbolo { public string id, nome; public int paga; public float probabilita; }
        [Serializable] public class Due { public float paga, probabilita; }
        [Serializable] public class Rullo { public int[] giro; }

        public string nome;
        public int[] puntate;
        public List<Simbolo> simboli = new List<Simbolo>();
        public Due dueUguali;
        public List<Rullo> rulli = new List<Rullo>();

        static SlotRegole s_regole;

        public static SlotRegole Leggi()
        {
            if (s_regole == null)
            {
                var t = Resources.Load<TextAsset>("Salento/slot");
                s_regole = t != null ? JsonUtility.FromJson<SlotRegole>(t.text) : new SlotRegole();
            }
            return s_regole;
        }

        /// <summary>Che cosa esce sui tre rulli (numeri di 'simboli') e quanto paga. Il risultato si sa prima che girino.</summary>
        public int Estrai(int puntata, int[] uscita)
        {
            float caso = UnityEngine.Random.value;
            for (int i = 0; i < simboli.Count; i++)
            {
                caso -= simboli[i].probabilita;
                if (caso >= 0f) continue;
                uscita[0] = uscita[1] = uscita[2] = i;
                return puntata * simboli[i].paga;
            }
            // tre diversi; se ne escono due uguali, il terzo sta su un rullo a caso
            int a = UnityEngine.Random.Range(0, simboli.Count), b = Altro(a, a), c = Altro(a, b);
            bool due = caso - dueUguali.probabilita < 0f;
            uscita[0] = a; uscita[1] = b; uscita[2] = c;
            if (!due) return 0;
            int solo = UnityEngine.Random.Range(0, 3);
            uscita[solo] = b;
            uscita[(solo + 1) % 3] = uscita[(solo + 2) % 3] = a;
            return Mathf.RoundToInt(puntata * dueUguali.paga);
        }

        int Altro(int a, int b)
        {
            int n;
            do n = UnityEngine.Random.Range(0, simboli.Count); while (n == a || n == b);
            return n;
        }

        /// <summary>Com'è andata, a parole: "Tre pasticciotti", "Due uguali", "Niente".</summary>
        public string Esito(int[] uscita)
        {
            if (uscita[0] == uscita[1] && uscita[1] == uscita[2])
            {
                string s = simboli[uscita[0]].nome;
                return char.ToUpper(s[0]) + s.Substring(1);
            }
            return uscita[0] == uscita[1] || uscita[1] == uscita[2] || uscita[0] == uscita[2] ? "Due uguali" : "Niente";
        }
    }

    /// <summary>
    /// Come si muovono i tre rulli, uguale sulla macchina e nel pannello: partono uno dopo l'altro, si bloccano da sinistra con un
    /// colpetto, e l'ultimo si fa aspettare quando i primi due sono uguali.
    /// </summary>
    public class SlotRulli
    {
        public const int Celle = 10;                       // simboli su ogni striscia
        const float Veloce = 17f, Assesta = 0.4f;          // caselle al secondo; il colpetto finale

        /// <summary>Il punto della striscia che sta sulla riga, in caselle: la casella i ha il centro in i + 0,5. Girando cala.</summary>
        public readonly float[] giro = new float[3];
        /// <summary>Quanti rulli si sono già bloccati, e da quanto girano.</summary>
        public int Fermi { get; private set; }
        public float Ora { get; private set; }

        readonly SlotRegole m_regole;
        readonly float[] m_da = new float[3], m_meta = new float[3], m_dura = new float[3], m_fermo = new float[3];
        int[] m_uscita;

        public SlotRulli(SlotRegole regole)
        {
            m_regole = regole;
            for (int r = 0; r < 3; r++) giro[r] = UnityEngine.Random.Range(0, Celle) + 0.5f;
        }

        public void Parte(int[] uscita)
        {
            m_uscita = uscita;
            Ora = 0f;
            Fermi = 0;
            for (int r = 0; r < 3; r++) { m_dura[r] = 0f; m_fermo[r] = -1f; }
        }

        /// <summary>Un fotogramma. Falso quando i tre rulli sono fermi.</summary>
        public bool Avanza(float dt)
        {
            Ora += dt;
            bool attesa = m_uscita[0] == m_uscita[1], gira = false;
            for (int r = 0; r < 3; r++)
            {
                if (m_fermo[r] >= 0f)
                {
                    float s = Ora - m_fermo[r];
                    giro[r] = s < Assesta ? m_meta[r] - 0.10f * Mathf.Exp(-9f * s) * Mathf.Sin(30f * s) : m_meta[r];
                    gira |= s < Assesta;
                    continue;
                }
                gira = true;
                float parte = r * 0.07f, frena = 0.95f + r * 0.6f + (r == 2 && attesa ? 1.5f : 0f);
                float v = Veloce * Mathf.Clamp01((Ora - parte) / 0.25f) * (r == 2 && attesa ? Mathf.Lerp(1f, 0.55f, (Ora - 1.9f) / 1.2f) : 1f);
                if (Ora < frena) { giro[r] -= v * dt; continue; }
                if (m_dura[r] <= 0f)
                {
                    m_da[r] = giro[r];
                    m_meta[r] = Casella(r, m_uscita[r], giro[r]);
                    m_dura[r] = 2f * (m_da[r] - m_meta[r]) / Mathf.Max(v, 6f);
                    m_fermo[r] = -1f;
                }
                float x = Mathf.Clamp01((Ora - frena) / m_dura[r]);
                giro[r] = Mathf.Lerp(m_da[r], m_meta[r], 1f - (1f - x) * (1f - x));
                if (x < 1f) continue;
                m_fermo[r] = Ora;
                Fermi++;
            }
            if (!gira) Ferma();
            return gira;
        }

        /// <summary>Tutti fermi, col simbolo giusto in mezzo.</summary>
        public void Ferma()
        {
            for (int r = 0; r < 3; r++) giro[r] = Mathf.Repeat(Mathf.Floor(giro[r]) + 0.5f, Celle);
        }

        /// <summary>La prossima casella con questo simbolo, almeno tre più avanti.</summary>
        float Casella(int rullo, int simbolo, float da)
        {
            var striscia = m_regole.rulli[rullo].giro;
            int c = Mathf.FloorToInt(da - 3f);
            for (int i = 0; i < Celle; i++, c--)
                if (striscia[(c % Celle + Celle) % Celle] == simbolo) return c + 0.5f;
            return c + 0.5f;
        }
    }
}
