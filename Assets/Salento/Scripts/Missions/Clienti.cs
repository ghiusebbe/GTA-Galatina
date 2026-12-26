using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le regole del tassista abusivo: chi prende il taxi, dove va, che cosa dice, che cosa lo fa stare male e quanto paga.
    /// Solo conti e testi, da Resources/Salento/tassista.json; che cosa succede per strada è in TassistaAbusivo.cs.
    /// </summary>
    public static class Clienti
    {
        [Serializable] public class Posto { public string poi, nome, a, dial; }

        /// <summary>Che cosa riempie la barra del cliente: 0 = non ci fa caso, 1 = normale.</summary>
        [Serializable] public class Soffre { public float curve, frenate, derapate, botte, lento, contromano, veloce; }

        [Serializable]
        public class Cliente
        {
            public string id, tipo, nome, umore;
            public int model, peso = 1, mancia, sporca;
            public bool donna, dialetto;
            public List<int> ore = new List<int>();
            public List<string> da = new List<string>(), mete = new List<string>();
            public Soffre soffre = new Soffre();
            /// <summary>Metri al secondo di media per arrivare in tempo.</summary>
            public float velocita = 9f;
            public List<DialogueLine> sale = new List<DialogueLine>(), meta = new List<DialogueLine>(), botta = new List<DialogueLine>(), lento = new List<DialogueLine>(),
                contromano = new List<DialogueLine>(), basta = new List<DialogueLine>(), bene = new List<DialogueLine>(), male = new List<DialogueLine>();

            /// <summary>Lavora a quest'ora? Le ore possono passare la mezzanotte.</summary>
            public bool InGiro(float ora) => ore.Count < 2 || (ore[0] < ore[1] ? ora >= ore[0] && ora < ore[1] : ora >= ore[0] || ora < ore[1]);
        }

        [Serializable]
        public class Tassista
        {
            public int model, auto, dopo = 3;
            public float secondi = 60f;
            public List<DialogueLine> prima = new List<DialogueLine>(), ancora = new List<DialogueLine>();
        }

        [Serializable]
        public class Regole
        {
            public string citta = "lecce";
            public float tariffa = 8f, alKm = 9f, fretta = 0.6f, respiro = 20f;
            public int persi = 3, traguardo = 10, premio = 500;
            public List<string> chiamate = new List<string>();
            public List<Posto> posti = new List<Posto>();
            public List<Cliente> clienti = new List<Cliente>();
            public Tassista tassista = new Tassista();
        }

        static Regole s_regole;
        public static Regole R
        {
            get
            {
                if (s_regole != null) return s_regole;
                var ta = Resources.Load<TextAsset>("Salento/tassista");
                return s_regole = ta != null ? JsonUtility.FromJson<Regole>(ta.text) : new Regole();
            }
        }

        /// <summary>Un cliente a caso fra quelli in giro a quest'ora, secondo il peso; mai gli ultimi due portati. Null se non c'è nessuno.</summary>
        public static Cliente Scegli(float ora, List<string> ultimi, System.Random caso)
        {
            int tutti = 0;
            foreach (var c in R.clienti) if (c.InGiro(ora) && !ultimi.Contains(c.id)) tutti += c.peso;
            int n = tutti > 0 ? caso.Next(tutti) : 0;
            foreach (var c in R.clienti)
            {
                if (!c.InGiro(ora) || ultimi.Contains(c.id)) continue;
                if (n < c.peso) return c;
                n -= c.peso;
            }
            return null;
        }

        public static Posto Luogo(string poi)
        {
            foreach (var p in R.posti) if (p.poi == poi) return p;
            return null;
        }

        /// <summary>Le battute coi nomi di chi guida e del posto dove si va.</summary>
        public static List<DialogueLine> Righe(List<DialogueLine> da, bool dialetto, Posto dove)
        {
            string io = Telefono.SonoGino ? "Gino" : "Uccio";
            string a = dove == null ? "" : dialetto && !string.IsNullOrEmpty(dove.dial) ? dove.dial : dove.a, nome = dove == null ? "" : dove.nome;
            string Metti(string s, string qui) => string.IsNullOrEmpty(s) ? s : s.Replace("{io}", io).Replace("{a}", qui).Replace("{A}", Maiuscola(qui)).Replace("{dove}", Maiuscola(nome));
            var righe = new List<DialogueLine>();
            foreach (var l in da) righe.Add(new DialogueLine { speaker = Metti(l.speaker, a), text = Metti(l.text, a), it = Metti(l.it, dove == null ? "" : dove.a), duration = l.duration });
            return righe;
        }

        static string Maiuscola(string s) => string.IsNullOrEmpty(s) ? s : char.ToUpperInvariant(s[0]) + s.Substring(1);

        // ------------------------------------------------------------------ come sta il cliente

        /// <summary>Come si sta guidando in questo momento.</summary>
        public struct Guida
        {
            public float laterale, frenata;      // m/s²
            public float kmh, pianoDa;           // da quanti secondi si va piano
            public bool derapa, contromano;
            public int stelle;
        }

        const float Piano = 25f, Allegro = 45f, Troppo = 65f;

        /// <summary>Di quanto sale (o scende) la barra al secondo.</summary>
        public static float AlSecondo(Soffre s, in Guida g)
        {
            float su = s.curve * Mathf.Clamp(Mathf.Abs(g.laterale) - 4.5f, 0f, 5f) * 0.035f
                + s.frenate * Mathf.Clamp(g.frenata - 6f, 0f, 5f) * 0.05f
                + (g.derapa ? s.derapate * 0.25f : 0f)
                + (g.contromano ? s.contromano * 0.15f : 0f)
                + s.veloce * Mathf.Clamp01((g.kmh - Troppo) / 25f) * 0.12f
                + (g.pianoDa > 4f ? s.lento * 0.045f : 0f)
                + Mathf.Min(g.stelle, 3) * 0.04f;
            if (su > 0f) return su;
            return g.kmh > Allegro ? -0.03f - s.lento * 0.06f : -0.03f;
        }

        /// <summary>Quanto sale tutto insieme per una botta che ha tolto tanta salute all'auto.</summary>
        public static float Botta(Soffre s, float danno) => s.botte * Mathf.Clamp(danno / 250f, 0.1f, 0.5f);

        public static bool VaPiano(float kmh) => kmh < Piano;

        // ------------------------------------------------------------------ tempo e soldi

        public static float Secondi(Cliente c, float metri) => R.respiro + metri / Mathf.Max(3f, c.velocita);

        /// <summary>Quanto paga all'arrivo: la corsa, di più se avanza tempo, e la mancia secondo come sta. In ritardo solo la corsa.</summary>
        public static int Paga(Cliente c, float metri, float avanza, float barra, out int mancia)
        {
            float corsa = R.tariffa + R.alKm * metri / 1000f;
            mancia = avanza > 0f ? Mathf.RoundToInt(c.mancia * (1f - Mathf.Clamp01(barra))) : 0;
            return Mathf.RoundToInt(corsa * (1f + R.fretta * Mathf.Clamp01(avanza / Secondi(c, metri)))) + mancia;
        }
    }
}
