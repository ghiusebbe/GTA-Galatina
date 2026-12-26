using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le regole del cavallo di ritorno: chi sono i padroni delle auto rubate, che cosa dicono, quanto pagano per riaverla e quante hanno il
    /// localizzatore. Solo conti e testi, da Resources/Salento/cavallo_di_ritorno.json; che cosa succede nel mondo è in CavalloDiRitorno.cs.
    /// </summary>
    public static class Padroni
    {
        [Serializable] public class Amico { public int model, arma; }

        [Serializable]
        public class Padrone
        {
            public string id;
            /// <summary>paga, carabinieri (se li è portati), amici (idem).</summary>
            public string fa;
            public bool donna, dialetto;
            public int model;
            /// <summary>Euro in più o in meno quando si paga.</summary>
            public int mancia;
            public List<Amico> amici = new List<Amico>();
            public List<DialogueLine> telefono = new List<DialogueLine>(), incontro = new List<DialogueLine>(), dopo = new List<DialogueLine>();

            /// <summary>Come si chiama sul telefono e nei sottotitoli: chi è davvero si deve capire da come parla.</summary>
            public string Nome => donna ? "La padrona" : "Il padrone";
            public string Al => donna ? "alla padrona" : "al padrone";
        }

        [Serializable] class Fascia { public int fino, suCento; }
        [Serializable] class Satellite { public bool dialetto; public List<DialogueLine> righe = new List<DialogueLine>(); }
        [Serializable]
        class Regole
        {
            public float riscatto = 2f, riscattoPulita = 2.5f, quarantena = 8f;
            public List<Fascia> localizzatori = new List<Fascia>();
            public List<Padrone> padroni = new List<Padrone>();
            public List<Satellite> satellite = new List<Satellite>();
        }

        static Regole s_regole;
        static Regole R
        {
            get
            {
                if (s_regole != null) return s_regole;
                var ta = Resources.Load<TextAsset>("Salento/cavallo_di_ritorno");
                return s_regole = ta != null ? JsonUtility.FromJson<Regole>(ta.text) : new Regole();
            }
        }

        /// <summary>Ore di gioco da lasciare nascosta l'auto per sapere se la cercano.</summary>
        public static float Quarantena => R.quarantena;

        public static Padrone Di(string id)
        {
            if (!string.IsNullOrEmpty(id)) foreach (var p in R.padroni) if (p.id == id) return p;
            return null;
        }

        /// <summary>"Ridata al padrone", o alla padrona.</summary>
        public static string Ridata(AutoCercata a) => "Ridata " + (Di(a.padrone)?.Al ?? "al padrone");

        /// <summary>Quanto paga il padrone, ridotta com'è; di più se si sa già che non ha il localizzatore. A decine di euro.</summary>
        public static int Riscatto(int model, float salute, bool pulita) =>
            Mathf.RoundToInt(ListaAuto.Paga(model, salute) * (pulita ? R.riscattoPulita : R.riscatto) / 10f) * 10;

        /// <summary>Di chi è l'auto appena rubata, e se ha il localizzatore: più è cara, più è facile. La prima di tutte è di uno che paga, e non ce l'ha.</summary>
        public static void Assegna(AutoCercata a, string ultimo, System.Random caso)
        {
            bool prima = string.IsNullOrEmpty(ultimo);
            var chi = R.padroni.FindAll(p => prima ? p.fa == "paga" : p.id != ultimo);
            a.padrone = chi.Count > 0 ? chi[caso.Next(chi.Count)].id : "";
            a.pulita = false;
            int valore = VehicleCatalog.Valore(a.model);
            var f = R.localizzatori.Find(x => x.fino == 0 || valore <= x.fino);
            a.localizzatore = !prima && f != null && caso.Next(100) < f.suCento;
        }

        /// <summary>Le battute coi nomi, il prezzo e il posto; al telefono chi risponde è "(al telefono)".</summary>
        public static List<DialogueLine> Righe(List<DialogueLine> da, Padrone p, int prezzo, string dove, bool telefono = false)
        {
            string io = Telefono.SonoGino ? "Gino" : "Uccio", quanto = prezzo.ToString();
            string Metti(string s) => string.IsNullOrEmpty(s) ? s : s.Replace("{io}", io).Replace("{chi}", p.Nome).Replace("{prezzo}", quanto).Replace("{dove}", dove);
            var righe = new List<DialogueLine>();
            foreach (var l in da)
            {
                string chi = Metti(l.speaker);
                righe.Add(new DialogueLine { speaker = telefono && chi == p.Nome ? chi + " (al telefono)" : chi, text = Metti(l.text), it = Metti(l.it), duration = l.duration });
            }
            return righe;
        }

        /// <summary>Che cosa dice chi ha seguito l'auto col localizzatore.</summary>
        public static List<DialogueLine> Localizzata(Padrone p)
        {
            var s = R.satellite.Find(x => x.dialetto == p.dialetto);
            return s != null ? s.righe : p.incontro;
        }
    }
}
