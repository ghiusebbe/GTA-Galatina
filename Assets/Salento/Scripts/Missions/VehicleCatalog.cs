using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Missions
{
    [Serializable]
    public class VehicleClassSpec
    {
        public string id;
        public string tipo;
        public int valore;    // quanti euro la paga Don Mimmo se è sana (ListaAuto); 0 = non la vuole
        public float[] size;
        public float[] seat;
        public float mass;
        public float torque;
        public float maxSpeed;
        public float steer;
        public float wheelRadius;
        public float fwdGrip;
        public float sideGrip;
        public bool showsDriver;
    }

    [Serializable]
    public class VehicleEntry
    {
        public int model;
        public string marca;
        public string modello;
        public string ispirato_a;
        public int peso;
        public string tipo;   // auto (se vuoto), moto, ape, furgone, camion, bus, trattore
        public string classe; // profilo fisico in "classi" (es. utilitaria, berlina, sportiva, supercar...)
        public int valore;    // come quello della classe, per i mezzi che valgono di più o di meno
        public string targa;  // tipo di targa in targhe.json; se vuoto la moderna (da moto per moto e Ape)

        // override fisici opzionali sul singolo veicolo (> 0 sovrascrive la classe)
        public float mass;
        public float torque;
        public float maxSpeed;
        public float steer;
        public float wheelRadius;
        public float fwdGrip;
        public float sideGrip;
        public float[] seat;   // posto di guida [x, y, z] in metri: serve alle moto, ognuna ha la sella alla sua altezza
        public float[] manubrio;   // moto: manopola destra, capo interno e capo esterno [x, y, z, x, y, z] in metri (Core/ManiManubrio.cs)
        public float[] pedane;     // moto: dove poggia la suola destra [x, y, z] in metri; la sinistra è allo specchio, o altre tre misure
        public float gambe;        // moto con la carena larga: di quanti gradi si aprono le ginocchia

        public string DisplayName => string.IsNullOrEmpty(modello) ? marca : $"{marca} {modello}";
    }

    [Serializable]
    class VehicleList
    {
        public List<VehicleClassSpec> classi = new List<VehicleClassSpec>();
        public List<VehicleEntry> veicoli = new List<VehicleEntry>();
    }

    /// <summary>
    /// Catalogo modulare dei veicoli (marche italiane storpiate + profili fisici) da Resources/Salento/veicoli.json.
    /// Il "tipo" e la "classe" decidono forma e guida del veicolo (vedi Core/Car.cs).
    /// </summary>
    public static class VehicleCatalog
    {
        static Dictionary<int, VehicleEntry> s_byModel;
        static Dictionary<string, VehicleClassSpec> s_classes;
        static List<VehicleEntry> s_parked;

        static void Load()
        {
            if (s_byModel != null) return;
            s_byModel = new Dictionary<int, VehicleEntry>();
            s_classes = new Dictionary<string, VehicleClassSpec>();
            s_parked = new List<VehicleEntry>();

            var ta = Resources.Load<TextAsset>("Salento/veicoli");
            if (ta == null) return;
            var list = JsonUtility.FromJson<VehicleList>(ta.text);
            if (list == null) return;

            if (list.classi != null)
                foreach (var c in list.classi)
                    if (c != null && !string.IsNullOrEmpty(c.id))
                        s_classes[c.id] = c;

            if (list.veicoli != null)
            {
                foreach (var v in list.veicoli)
                {
                    if (v == null) continue;
                    s_byModel[v.model] = v;
                    if (v.peso > 0)
                    {
                        s_parked.Add(v);
                    }
                }
            }
        }

        public static VehicleEntry GetEntry(int model)
        {
            Load();
            return s_byModel.TryGetValue(model, out var v) ? v : null;
        }

        public static VehicleClassSpec GetClassSpec(string classId)
        {
            Load();
            return !string.IsNullOrEmpty(classId) && s_classes.TryGetValue(classId, out var c) ? c : null;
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

        /// <summary>Quanti euro vale per Don Mimmo, sana; 0 se non la vuole.</summary>
        public static int Valore(int model)
        {
            var v = GetEntry(model);
            return v == null ? 0 : v.valore > 0 ? v.valore : GetClassSpec(v.classe)?.valore ?? 0;
        }

        /// <summary>I mezzi che si vedono in giro e valgono fra 'da' e 'a' euro.</summary>
        public static List<int> InVendita(int da, int a)
        {
            Load();
            var quali = new List<int>();
            foreach (var v in s_parked)
            {
                int euro = Valore(v.model);
                if (euro > 0 && euro >= da && euro <= a) quali.Add(v.model);
            }
            return quali;
        }

        /// <summary>Modello a caso per le auto parcheggiate, secondo i pesi del file (più Pandora e Apette che Maserotti).</summary>
        public static int RandomParkedModel(System.Random rng, int fallback, System.Func<VehicleEntry, bool> filtro = null)
        {
            Load();
            int tot = 0;
            foreach (var v in s_parked) if (filtro == null || filtro(v)) tot += v.peso;
            if (tot <= 0) return fallback;
            int x = rng.Next(tot);
            foreach (var v in s_parked)
            {
                if (filtro != null && !filtro(v)) continue;
                if (x < v.peso) return v.model;
                x -= v.peso;
            }
            return fallback;
        }
    }
}
