using System;
using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Chi c'è in rubrica, da quando, e che cosa risponde: tutto da Resources/Salento/telefono.json (regole in Docs/Salento/TELEFONO.md).
    /// Come si apre e si usa il telefono è in MissionHUD.Telefono.cs, che cosa succede dopo la chiamata in SalentoActivities.Telefono.cs.
    /// </summary>
    public static class Telefono
    {
        [Serializable]
        public class Faccia
        {
            /// <summary>Il nome di chi parla o dà lavoro nelle missioni; faccia = Hud/telefono_volto_[faccia].png.</summary>
            public string chi, faccia;
            /// <summary>Come compare sul telefono, se non col suo nome ("Numero privato").</summary>
            public string nome;
            /// <summary>Come lo chiama la nonna in mezzo a una frase ("lu Scarpone").</summary>
            public string dice;
        }

        [Serializable]
        public class Risposta
        {
            public string quando;
            public List<DialogueLine> righe = new List<DialogueLine>();
        }

        [Serializable]
        public class Contatto
        {
            public string id, nome, breve, che;
            public int costo;
            public float alKm;
            /// <summary>consiglio, auto, taxi, ripara.</summary>
            public string fa;
            /// <summary>Missioni compiute: da quando c'è, quando sparisce, quando torna, da quando non si paga.</summary>
            public string da, sparisce, torna, gratisDa;
            /// <summary>Non è sul telefono di Gino.</summary>
            public bool soloUccio;
            /// <summary>La missione dopo cui ha anche la lista delle auto da portargli (AutoSuCommissione), e che cosa c'è scritto allora in rubrica.</summary>
            public string lista, cheLista;
            public List<Risposta> risposte = new List<Risposta>();

            /// <summary>Quante volte ha già risposto: chi ha più risposte le alterna.</summary>
            [NonSerialized] public int giro;
        }

        [Serializable]
        class Dati
        {
            public List<Faccia> facce = new List<Faccia>();
            public List<Contatto> contatti = new List<Contatto>();
        }

        static Dati s_dati;
        static Dati Tutto
        {
            get
            {
                if (s_dati != null) return s_dati;
                var ta = Resources.Load<TextAsset>("Salento/telefono");
                return s_dati = ta != null ? JsonUtility.FromJson<Dati>(ta.text) : new Dati();
            }
        }

        public static IReadOnlyList<Contatto> Contatti => Tutto.contatti;

        /// <summary>"Don Mimmo (al telefono)" è Don Mimmo.</summary>
        public static string Chi(string speaker) => speaker.Replace(" (al telefono)", "");

        static Faccia Di(string chi)
        {
            foreach (var f in Tutto.facce) if (f.chi == chi) return f;
            return null;
        }

        /// <summary>L'immagine tonda di chi chiama; chi non ce l'ha è una sagoma.</summary>
        public static Texture2D Volto(string chi)
        {
            var f = Di(chi);
            return Hud.Immagine("telefono_volto_" + (f == null || string.IsNullOrEmpty(f.faccia) ? "privato" : f.faccia));
        }

        /// <summary>Il nome sul telefono: il Ragioniere è un "Numero privato".</summary>
        public static string Nome(string chi)
        {
            var f = Di(chi);
            return f == null || string.IsNullOrEmpty(f.nome) ? chi : f.nome;
        }

        static string Dice(string chi)
        {
            var f = Di(chi);
            return f == null || string.IsNullOrEmpty(f.dice) ? chi : f.dice;
        }

        public static bool SonoGino => Looks.PlayerModel == 7;

        static bool Fatta(SalentoSave save, string missione) => !string.IsNullOrEmpty(missione) && save.IsCompleted(missione);

        /// <summary>La rubrica segue la storia: chi ti ha venduto sparisce, chi ti credeva morto pure, poi tornano. Quella di Gino no.</summary>
        public static bool InRubrica(Contatto c, SalentoSave save, bool gino)
        {
            if (gino) return !c.soloUccio;
            if (!string.IsNullOrEmpty(c.da) && !Fatta(save, c.da)) return false;
            return !Fatta(save, c.sparisce) || Fatta(save, c.torna);
        }

        public static bool Gratis(Contatto c, SalentoSave save) => c.costo == 0 || Fatta(save, c.gratisDa);

        /// <summary>Quanto costa scritto in rubrica.</summary>
        public static string Prezzo(Contatto c, SalentoSave save) => Gratis(c, save) ? "gratis" : c.alKm > 0f ? "da " + Hud.Euro(c.costo) : Hud.Euro(c.costo);

        /// <summary>Le battute per quello che sta succedendo, coi nomi al posto giusto. Con più versioni le alterna.</summary>
        public static List<DialogueLine> Risponde(Contatto c, string quando, string chi, string dove)
        {
            var adatte = c.risposte.FindAll(r => r.quando == quando);
            var righe = new List<DialogueLine>();
            if (adatte.Count == 0) return righe;
            string io = SonoGino ? "Gino" : "Uccio";
            string Metti(string s) => string.IsNullOrEmpty(s) ? s : s.Replace("{io}", io).Replace("{chi}", Dice(chi)).Replace("{dove}", dove);
            foreach (var l in adatte[c.giro++ % adatte.Count].righe)
                righe.Add(new DialogueLine { speaker = Metti(l.speaker), text = Metti(l.text), it = Metti(l.it), duration = l.duration });
            return righe;
        }
    }
}
