using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    [Serializable]
    public class PlayerOutfitEntry
    {
        public string id;
        public string label;
        public string risorsa;
    }

    [Serializable]
    public class CharacterEntry
    {
        public int model;
        public string id;
        public string nome;
        public string archetipo;
        public string risorsa;
        public string fallbackRisorsa;
        public string tintaVestiti;
        public string tintaPelle;
        public float altezza = 1f;
        public float larghezza = 1f;
        public bool randomizza;
        /// <summary>Cartella con texture da mettere al posto di quelle del modello che hanno lo stesso nome (un'altra divisa sullo stesso corpo).</summary>
        public string texture;
        /// <summary>Come cammina e come sta fermo: un id di andature.json. Vuoto: se è "randomizza" pesca dall'archetipo, se no cammina come tutti.</summary>
        public string andatura;
        /// <summary>Un id di "corporature". Vuoto: se è "randomizza" pesca dall'archetipo, se no resta il corpo del modello.</summary>
        public string corporatura;
    }

    /// <summary>Un'andatura o una corporatura con quanto spesso esce ("normale" = come tutti).</summary>
    [Serializable]
    public class AndaturaPeso
    {
        public string id;
        public int peso = 1;
    }

    [Serializable]
    public class CrowdArchetype
    {
        public string id;
        public int peso;
        public List<string> risorse = new List<string>();
        public float scalaMin = 0.94f;
        public float scalaMax = 1.06f;
        public float larghezzaMin = 0.94f;
        public float larghezzaMax = 1.06f;
        public float velocitaMin = 0.88f;
        public float velocitaMax = 1.12f;
        public List<string> tinteVestiti = new List<string>();
        public List<string> tintePelle = new List<string>();
        public List<AndaturaPeso> andature = new List<AndaturaPeso>();
        public List<AndaturaPeso> corporature = new List<AndaturaPeso>();
    }

    [Serializable]
    public class CrowdSettings
    {
        public bool preferisciUal = true;
        public List<int> modelliPedoni = new List<int>();
        public List<int> modelliGuidatori = new List<int>();
    }

    [Serializable]
    class CharacterCatalogData
    {
        public List<PlayerOutfitEntry> outfitsGiocatore = new List<PlayerOutfitEntry>();
        public List<CharacterEntry> personaggi = new List<CharacterEntry>();
        public List<CrowdArchetype> archetipi = new List<CrowdArchetype>();
        public List<Corporatura> corporature = new List<Corporatura>();
        public CrowdSettings folla = new CrowdSettings();
        /// <summary>Come cominciano i nomi dei modelli di donna.</summary>
        public List<string> donne = new List<string>();
    }

    /// <summary>
    /// Catalogo modulare dei personaggi da Resources/Salento/personaggi.json.
    /// Permette di definire eroi, vestiti del giocatore, archetipi di folla e regole di variazione
    /// senza modificare codice C#.
    /// </summary>
    public static class CharacterCatalog
    {
        static bool s_loaded;
        static CharacterCatalogData s_data;
        static Dictionary<int, CharacterEntry> s_byModel;
        static Dictionary<string, CrowdArchetype> s_archetypes;
        static List<CrowdArchetype> s_weightedArchetypes;
        static int s_totalArchetypeWeight;
        static (string id, string label)[] s_outfitsCache;
        static readonly Dictionary<string, GameObject> s_prefabCache = new Dictionary<string, GameObject>();
        static readonly Dictionary<string, List<string>> s_availableResourcesByArchetype = new Dictionary<string, List<string>>();

        static readonly (string id, string label)[] DefaultOutfits =
        {
            ("uccio",          "Felpa marrone"),
            ("uccio_camicia",  "Camicia azzurra"),
            ("uccio_jeans",    "Giubbotto jeans"),
            ("uccio_quadri",   "Camicia a quadri"),
            ("uccio_estate",   "Polo estiva"),
            ("uccio_tuta",     "Tuta sportiva"),
            ("uccio_elegante", "Giacca e cravatta"),
        };

        /// <summary>Quel modello ha il corpo di una donna?</summary>
        public static bool Donna(string risorsa)
        {
            EnsureLoaded();
            if (string.IsNullOrEmpty(risorsa)) return false;
            string nome = risorsa.Substring(risorsa.LastIndexOf('/') + 1);
            foreach (var d in s_data.donne) if (nome.StartsWith(d, StringComparison.Ordinal)) return true;
            return false;
        }

        /// <summary>Le corporature che ci sono, nell'ordine del file.</summary>
        public static IReadOnlyList<Corporatura> Corporature
        {
            get { EnsureLoaded(); return s_data.corporature; }
        }

        /// <summary>null se l'id è vuoto o non c'è.</summary>
        public static Corporatura GetCorporatura(string id)
        {
            if (!string.IsNullOrEmpty(id)) foreach (var c in Corporature) if (c.id == id) return c;
            return null;
        }

        static void EnsureLoaded()
        {
            if (s_loaded) return;
            s_loaded = true;
            s_byModel = new Dictionary<int, CharacterEntry>();
            s_archetypes = new Dictionary<string, CrowdArchetype>();
            s_weightedArchetypes = new List<CrowdArchetype>();
            s_totalArchetypeWeight = 0;

            var ta = Resources.Load<TextAsset>("Salento/personaggi");
            if (ta != null)
            {
                try
                {
                    s_data = JsonUtility.FromJson<CharacterCatalogData>(ta.text);
                }
                catch (Exception e)
                {
                    Debug.LogWarning("[Salento] Errore lettura personaggi.json: " + e.Message);
                }
            }
            if (s_data == null) s_data = new CharacterCatalogData();

            foreach (var c in s_data.personaggi)
                if (c != null) s_byModel[c.model] = c;

            foreach (var a in s_data.archetipi)
            {
                if (a == null || string.IsNullOrEmpty(a.id)) continue;
                s_archetypes[a.id] = a;
                if (a.peso > 0)
                {
                    s_weightedArchetypes.Add(a);
                    s_totalArchetypeWeight += a.peso;
                }
            }

            if (s_data.outfitsGiocatore != null && s_data.outfitsGiocatore.Count > 0)
            {
                s_outfitsCache = new (string id, string label)[s_data.outfitsGiocatore.Count];
                for (int i = 0; i < s_data.outfitsGiocatore.Count; i++)
                {
                    var o = s_data.outfitsGiocatore[i];
                    s_outfitsCache[i] = (o.id, string.IsNullOrEmpty(o.label) ? o.id : o.label);
                }
            }
            else
            {
                s_outfitsCache = DefaultOutfits;
            }
        }

        public static void Reload()
        {
            s_loaded = false;
            s_prefabCache.Clear();
            s_availableResourcesByArchetype.Clear();
            EnsureLoaded();
        }

        public static (string id, string label)[] PlayerOutfits
        {
            get { EnsureLoaded(); return s_outfitsCache; }
        }

        public static bool PreferUalForCrowd
        {
            get { EnsureLoaded(); return s_data.folla == null || s_data.folla.preferisciUal; }
        }

        public static string OutfitResource(string outfitId)
        {
            EnsureLoaded();
            if (s_data.outfitsGiocatore != null)
            {
                for (int i = 0; i < s_data.outfitsGiocatore.Count; i++)
                {
                    var o = s_data.outfitsGiocatore[i];
                    if (o.id == outfitId && !string.IsNullOrEmpty(o.risorsa))
                        return o.risorsa;
                }
            }
            return "Salento/Personaggi/" + (string.IsNullOrEmpty(outfitId) ? "uccio" : outfitId);
        }

        public static CharacterEntry GetCharacter(int model)
        {
            EnsureLoaded();
            return s_byModel.TryGetValue(model, out var e) ? e : null;
        }

        public static CrowdArchetype GetArchetype(string id)
        {
            EnsureLoaded();
            return !string.IsNullOrEmpty(id) && s_archetypes.TryGetValue(id, out var a) ? a : null;
        }

        public static CrowdArchetype PickCrowdArchetype(int hash)
        {
            EnsureLoaded();
            if (s_totalArchetypeWeight <= 0) return null;
            int pick = Mathf.Abs(hash) % s_totalArchetypeWeight;
            for (int i = 0; i < s_weightedArchetypes.Count; i++)
            {
                var a = s_weightedArchetypes[i];
                if (pick < a.peso) return a;
                pick -= a.peso;
            }
            return s_weightedArchetypes[0];
        }

        public static int PickPedestrianModel(System.Random rng, int[] fallback)
        {
            EnsureLoaded();
            var list = s_data.folla?.modelliPedoni;
            if (list != null && list.Count > 0) return list[rng.Next(list.Count)];
            return fallback != null && fallback.Length > 0 ? fallback[rng.Next(fallback.Length)] : 14;
        }

        public static int PickDriverModel(System.Random rng, int[] fallback)
        {
            EnsureLoaded();
            var list = s_data.folla?.modelliGuidatori;
            if (list != null && list.Count > 0) return list[rng.Next(list.Count)];
            return fallback != null && fallback.Length > 0 ? fallback[rng.Next(fallback.Length)] : 14;
        }

        /// <summary>Carica e memorizza in cache un prefab da Resources (restituisce null se non presente).</summary>
        public static GameObject LoadPrefab(string resourcePath)
        {
            if (string.IsNullOrEmpty(resourcePath)) return null;
            if (s_prefabCache.TryGetValue(resourcePath, out var cached)) return cached;
            var go = Resources.Load<GameObject>(resourcePath);
            s_prefabCache[resourcePath] = go;
            return go;
        }

        /// <summary>Restituisce le risorse UAL realmente esistenti su disco per un archetipo.</summary>
        public static List<string> AvailableResources(CrowdArchetype archetype)
        {
            if (archetype == null) return null;
            if (s_availableResourcesByArchetype.TryGetValue(archetype.id, out var cached)) return cached;
            var list = new List<string>();
            if (archetype.risorse != null)
            {
                for (int i = 0; i < archetype.risorse.Count; i++)
                {
                    string res = archetype.risorse[i];
                    if (LoadPrefab(res) != null) list.Add(res);
                }
            }
            s_availableResourcesByArchetype[archetype.id] = list;
            return list;
        }

        public static bool TryParseHex(string hex, out Color color)
        {
            if (!string.IsNullOrEmpty(hex) && ColorUtility.TryParseHtmlString(hex, out color))
                return true;
            color = Color.white;
            return false;
        }
    }
}
