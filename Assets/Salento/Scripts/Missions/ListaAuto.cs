using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>Un'auto della lista di Don Mimmo: che cos'è, in che paese e in che via sta, o se la guida qualcuno (gira).</summary>
    [Serializable]
    public class AutoCercata
    {
        public int model;
        public string paese, via;
        public bool gira, fatta;
        /// <summary>Il cavallo di ritorno (CavalloDiRitorno.cs): di chi è l'auto rubata adesso, se ha il localizzatore, se la si è nascosta e non l'ha
        /// cercata nessuno, se è stata ridata al padrone invece che portata a Don Mimmo.</summary>
        public string padrone;
        public bool localizzatore, pulita, resa;
        /// <summary>L'auto già rubata per questa voce: a risalirci l'antifurto non suona più e il padrone resta quello. Non si salva.</summary>
        internal Core.Car presa;
    }

    /// <summary>L'auto rubata lasciata in campagna per vedere se la cercano: com'è, dov'è e quante ore mancano. model 0 = nessuna.</summary>
    [Serializable]
    public class AutoNascosta
    {
        public int model;
        public float x, y, z, giro, salute, r, g, b, ore;
    }

    /// <summary>
    /// Le regole delle auto su commissione: che cosa chiede Don Mimmo, dove, e quanto paga. Solo conti, niente mondo: le auto in strada,
    /// il furto e la consegna sono in AutoSuCommissione.cs. I numeri in Resources/Salento/auto_commissione.json, i prezzi in veicoli.json.
    /// </summary>
    public static class ListaAuto
    {
        public const int Quante = 3;

        [Serializable] class Fascia { public int[] da, a; }
        [Serializable]
        class Regole
        {
            public int paesi, paesiInPiu, premio, premioInPiu, premioMassimo;
            public float rottame;
            public List<Fascia> liste = new List<Fascia>();
        }

        static Regole s_regole;
        static Regole R
        {
            get
            {
                if (s_regole != null) return s_regole;
                var ta = Resources.Load<TextAsset>("Salento/auto_commissione");
                return s_regole = ta != null ? JsonUtility.FromJson<Regole>(ta.text) : new Regole();
            }
        }

        /// <summary>Quanto la paga Don Mimmo: tutto se è sana, sempre meno con le botte (salute da 0 a 1). A decine di euro.</summary>
        public static int Paga(int model, float salute) =>
            Mathf.RoundToInt(VehicleCatalog.Valore(model) * Mathf.Lerp(R.rottame, 1f, Mathf.Clamp01(salute)) / 10f) * 10;

        /// <summary>Quello che aggiunge quando la lista è finita, sapendo quante ne sono già state finite prima.</summary>
        public static int Premio(int finite) => Mathf.Min(R.premio + R.premioInPiu * finite, R.premioMassimo);

        /// <summary>
        /// Una lista nuova. 'paesi' va dal più vicino all'officina al più lontano, ognuno con le vie dove si parcheggia; ogni auto sta in un
        /// paese diverso, più lontano e più cara a ogni lista finita. Una su tre non è parcheggiata: gira, e c'è uno al volante.
        /// Vuota se manca qualcosa (nessun paese, nessuna regola).
        /// </summary>
        public static List<AutoCercata> Nuova(int seme, int finite, List<(string id, List<string> vie)> paesi, List<int> ultime)
        {
            var lista = new List<AutoCercata>();
            if (R.liste.Count == 0 || paesi.Count < Quante) return lista;
            var caso = new System.Random(seme);
            var fascia = R.liste[Mathf.Min(finite, R.liste.Count - 1)];
            var liberi = paesi.GetRange(0, Mathf.Clamp(R.paesi + R.paesiInPiu * finite, Quante, paesi.Count));
            int gira = finite == 0 ? 1 + caso.Next(Quante - 1) : caso.Next(Quante);      // la prima di tutte è ferma, e in casa
            for (int i = 0; i < Quante; i++)
            {
                var adatte = VehicleCatalog.InVendita(fascia.da[i], fascia.a[i]);
                adatte.RemoveAll(m => ultime.Contains(m) || lista.Exists(x => x.model == m));
                if (adatte.Count == 0) return new List<AutoCercata>();
                int p = finite == 0 && i == 0 ? 0 : caso.Next(liberi.Count);
                var (id, vie) = liberi[p];
                liberi.RemoveAt(p);
                lista.Add(new AutoCercata { model = adatte[caso.Next(adatte.Count)], paese = id, gira = i == gira, via = i == gira ? "" : vie[caso.Next(vie.Count)] });
            }
            return lista;
        }
    }
}
