using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    [Serializable]
    public class VehicleEntry
    {
        public int model;
        public string marca;
        public string modello;
        public string ispirato_a;
        public int peso;
        public string tipo;   // auto (se vuoto), moto, ape, furgone, camion, bus, trattore

        public string DisplayName => string.IsNullOrEmpty(modello) ? marca : $"{marca} {modello}";
    }

    [Serializable]
    class VehicleList
    {
        public List<VehicleEntry> veicoli = new List<VehicleEntry>();
    }

    /// <summary>
    /// Nomi "salentini" dei veicoli (marche italiane storpiate) da Resources/Salento/veicoli.json.
    /// Il "tipo" decide forma e guida del veicolo (vedi Core/Car.cs).
    /// </summary>
    public static class VehicleCatalog
    {
        static Dictionary<int, VehicleEntry> s_byModel;
        static List<VehicleEntry> s_parked;
        static int s_totalWeight;

        static void Load()
        {
            if (s_byModel != null) return;
            s_byModel = new Dictionary<int, VehicleEntry>();
            s_parked = new List<VehicleEntry>();
            var ta = Resources.Load<TextAsset>("Salento/veicoli");
            if (ta == null) return;
            var list = JsonUtility.FromJson<VehicleList>(ta.text);
            foreach (var v in list.veicoli)
            {
                s_byModel[v.model] = v;
                if (v.peso > 0)
                {
                    s_parked.Add(v);
                    s_totalWeight += v.peso;
                }
            }
        }

        public static string GetKind(int model)
        {
            Load();
            return s_byModel.TryGetValue(model, out var v) && !string.IsNullOrEmpty(v.tipo) ? v.tipo : "auto";
        }

        public static string GetName(int model)
        {
            Load();
            return s_byModel.TryGetValue(model, out var v) ? v.DisplayName : null;
        }

        /// <summary>Modello a caso per le auto parcheggiate, secondo i pesi del file (più Pandora e Apette che Maserotti).</summary>
        public static int RandomParkedModel(System.Random rng, int fallback)
        {
            Load();
            if (s_totalWeight <= 0) return fallback;
            int x = rng.Next(s_totalWeight);
            foreach (var v in s_parked)
            {
                if (x < v.peso) return v.model;
                x -= v.peso;
            }
            return fallback;
        }
    }
}
