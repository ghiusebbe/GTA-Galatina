using System;
using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le regole della guerra dei parcheggi: dove sono, chi li tiene, che cosa dice, quanto rendono e ogni quanto arrivano i guai.
    /// Solo conti e testi, da Resources/Salento/parcheggi.json; che cosa succede lì è in GuerraParcheggi.cs.
    /// </summary>
    public static class Parcheggi
    {
        [Serializable] public class Amico { public int model, arma; }

        /// <summary>Quello che c'era prima. Le frasi sopra la testa sono stringhe, le battute coi sottotitoli hanno la traduzione.</summary>
        [Serializable]
        public class Padrone
        {
            public string nome;
            public int model;
            public List<Amico> amici = new List<Amico>();
            public List<string> guida = new List<string>(), basta = new List<string>(), botta = new List<string>(), nonpaga = new List<string>();
            public List<DialogueLine> chiede = new List<DialogueLine>(), paga = new List<DialogueLine>(), vento = new List<DialogueLine>(), vendi = new List<DialogueLine>(),
                nosordi = new List<DialogueLine>(), caccia = new List<DialogueLine>(), perde = new List<DialogueLine>(), torna = new List<DialogueLine>();
        }

        /// <summary>Quello che ci mette il giocatore. 'ecco': una riga per volta, quando si ritirano i soldi.</summary>
        [Serializable]
        public class Mio
        {
            public string nome;
            public int model, borghese;
            public List<string> guida = new List<string>(), basta = new List<string>(), botta = new List<string>(), tieni = new List<string>();
            public List<DialogueLine> ecco = new List<DialogueLine>(), vuoto = new List<DialogueLine>(), attacco = new List<DialogueLine>(), salvo = new List<DialogueLine>(),
                perso = new List<DialogueLine>(), vigili = new List<DialogueLine>(), controllo = new List<DialogueLine>();
        }

        [Serializable]
        public class Parcheggio
        {
            public string id, nome, al;
            /// <summary>Metri dal centro del paese, est e nord: un punto del parcheggio, e dove sta il parcheggiatore.</summary>
            public float[] dentro, posto;
            public float guarda;
            /// <summary>Quanto conta la gente della spiaggia e quanto quella dei locali.</summary>
            public float[] gente = { 0.5f, 0.5f };
            public float alOra;
            public int compra;
            public Padrone padrone = new Padrone();
            public Mio mio = new Mio();
        }

        [Serializable]
        public class Vigile
        {
            public int model;
            public List<DialogueLine> prende = new List<DialogueLine>();
        }

        [Serializable]
        public class Regole
        {
            public string citta = "gallipoli";
            public int prezzo = 5, premio = 500, marsupio = 260, vigili = 40;
            public float valido = 12f, graffio = 0.15f, apre = 8f, chiude = 25f, respiro = 14f, vinta = 6f;
            public float[] primo = { 14f, 20f }, cacciato = { 38f, 60f }, comprato = { 70f, 100f };
            public List<Parcheggio> parcheggi = new List<Parcheggio>();
            public Vigile vigile = new Vigile();
        }

        static Regole s_regole;
        public static Regole R
        {
            get
            {
                if (s_regole != null) return s_regole;
                var ta = Resources.Load<TextAsset>("Salento/parcheggi");
                return s_regole = ta != null ? JsonUtility.FromJson<Regole>(ta.text) : new Regole();
            }
        }

        // ------------------------------------------------------------------ di chi è (nel salvataggio)

        [Serializable]
        public class Stato
        {
            public string id;
            public bool mio, comprato;
            /// <summary>Euro nel marsupio; ore di gioco al prossimo guaio; ore che restano della sosta pagata.</summary>
            public float sacca, prossimo, pagato;
            /// <summary>Attacchi respinti.</summary>
            public int vinte;
        }

        /// <summary>Lo stato di un parcheggio nel salvataggio; la prima volta lo crea, ed è ancora dell'altro.</summary>
        public static Stato Di(SalentoSave save, string id)
        {
            foreach (var s in save.parcheggi) if (s.id == id) return s;
            var nuovo = new Stato { id = id };
            save.parcheggi.Add(nuovo);
            return nuovo;
        }

        public static int Miei(SalentoSave save)
        {
            int n = 0;
            foreach (var s in save.parcheggi) if (s.mio) n++;
            return n;
        }

        // ------------------------------------------------------------------ conti

        /// <summary>A quest'ora il parcheggiatore c'è. La chiusura può passare la mezzanotte (25 = l'una).</summary>
        public static bool Aperto(float ora) => (ora >= R.apre && ora < R.chiude) || ora + 24f < R.chiude;

        /// <summary>Quanto è pieno, da 0 a 1.</summary>
        /// <param name="tempo">1 sereno, 0 temporale: vedi Bagnanti.Tempo</param>
        public static float Pieno(Parcheggio p, float ora, float tempo) =>
            !Aperto(ora) ? 0f : Mathf.Clamp01(p.gente[0] * GenteMare.Quanti(ora, tempo, false) + p.gente[1] * GenteMare.Quanti(ora, tempo, true));

        /// <summary>Euro presi fra 'da' e 'da' + 'ore': a mezz'ora per volta, perché dormendo ne passano tante insieme.</summary>
        public static float Incasso(Parcheggio p, float da, float ore, float tempo)
        {
            float soldi = 0f;
            for (float fatte = 0f; fatte < ore; fatte += 0.5f)
            {
                float passo = Mathf.Min(0.5f, ore - fatte);
                soldi += passo * p.alOra * Pieno(p, Mathf.Repeat(da + fatte + passo * 0.5f, 24f), tempo);
            }
            return soldi;
        }

        public static float ACaso(float[] fra, System.Random caso) => fra[0] + (fra[1] - fra[0]) * (float)caso.NextDouble();

        /// <summary>Ore al prossimo guaio, dopo averne passato uno: chi è stato pagato torna più tardi, chi le ha già prese pure.</summary>
        public static float Pausa(Stato s, System.Random caso) => ACaso(s.comprato ? R.comprato : R.cacciato, caso) + s.vinte * R.vinta;

        /// <summary>Le battute coi nomi e i soldi al posto giusto.</summary>
        public static List<DialogueLine> Righe(List<DialogueLine> da, string lui, int soldi, bool alTelefono = false)
        {
            string io = Telefono.SonoGino ? "Gino" : "Uccio", quanti = Hud.Migliaia(soldi);
            string Metti(string s) => string.IsNullOrEmpty(s) ? s : s.Replace("{io}", io).Replace("{lui}", lui).Replace("{prezzo}", quanti).Replace("{sacca}", quanti);
            var righe = new List<DialogueLine>();
            foreach (var l in da)
                righe.Add(new DialogueLine { speaker = l.speaker == "{lui}" && alTelefono ? lui + " (al telefono)" : Metti(l.speaker), text = Metti(l.text), it = Metti(l.it), duration = l.duration });
            return righe;
        }
    }
}
