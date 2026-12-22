using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Gestore della modularità visiva dei veicoli esportati da Modelli/veicoli.py.
    /// Ogni FBX in Resources/Salento/Veicoli/ contiene parti nominate e separate:
    ///   - Parti strutturali: Scocca, DettagliScocca, Abitacolo, Interni, ParaurtiAnt, ParaurtiPost,
    ///     Mascherina, FariAnt, FariPost, Specchietti, Scarico, Ruota0..3
    ///   - Moduli di serie: Mod_Spoiler, Mod_BarreTetto, Mod_Bagagli, Mod_Fascia, Mod_Modanatura, Mod_Bullbar, Mod_RuotaScorta,
    ///     Mod_Taxi, Mod_Rollbar, Mod_Lampeggiante, Mod_Cassone, Mod_Telone, Mod_Cassetta, Mod_Clima, Mod_Carena, Mod_Enduro, Mod_Viaggio
    ///   - Parti mobili e rompibili (le gestisce CarParts): Porta0..3 con il perno sulla cerniera, Faro0/1 (a scomparsa), Vetro_Parabrezza,
    ///     Vetro_Lunotto, Vetro_Lato0/1, Vetro_Porta0..3; i tratti dei moduli sugli sportelli si chiamano &lt;modulo&gt;_P0..3
    ///   - Moduli tuning opzionali (nascosti di default): Mod_Opt_Spoiler, Mod_Opt_Minigonne, Mod_Opt_PresaAria
    /// Permette di attivare, disattivare o elencare i moduli a runtime (Officina Don Mimmo, potenziamenti, modding).
    /// </summary>
    public static class VehicleCustomizer
    {
        public const string OptPrefix = "Mod_Opt_";
        public const string OptSpoiler = "Mod_Opt_Spoiler";
        public const string OptSkirts = "Mod_Opt_Minigonne";
        public const string OptScoop = "Mod_Opt_PresaAria";
        public const string StockSpoiler = "Mod_Spoiler";

        /// <summary>
        /// Nasconde tutti i moduli tuning opzionali (Mod_Opt_*) allo spawn, così i mezzi del traffico restano di serie.
        /// </summary>
        public static void ApplyDefaults(Transform visual)
        {
            if (visual == null) return;
            foreach (Transform t in visual.GetComponentsInChildren<Transform>(true))
            {
                if (t == visual) continue;
                if (t.name.StartsWith(OptPrefix))
                    t.gameObject.SetActive(false);
            }
        }

        /// <summary>
        /// Sincronizza i moduli estetici tuning con i livelli di elaborazione dell'Officina Don Mimmo.
        /// </summary>
        public static void ApplyTuningVisuals(Transform visual, int turboLevel, int handlingLevel, int armorLevel)
        {
            if (visual == null) return;
            bool showScoop = turboLevel >= 1;
            bool showSkirts = handlingLevel >= 1 || turboLevel >= 2;
            bool showGtWing = turboLevel >= 2 || handlingLevel >= 1;

            SetModule(visual, OptScoop, showScoop);
            SetModule(visual, OptSkirts, showSkirts);
            SetModule(visual, OptSpoiler, showGtWing);
        }

        /// <summary>Attiva o disattiva un singolo modulo nominato. Gestisce automaticamente l'esclusività fra alettone GT e lip di serie.</summary>
        public static bool SetModule(Transform visual, string moduleName, bool enabled)
        {
            var part = FindPart(visual, moduleName);
            if (part == null) return false;
            part.gameObject.SetActive(enabled);
            // i tratti del modulo che stanno sugli sportelli sono figli dello sportello: <modulo>_P0..3
            string onDoors = moduleName + "_P";
            foreach (Transform t in visual.GetComponentsInChildren<Transform>(true))
                if (t.name.Length == onDoors.Length + 1 && t.name.StartsWith(onDoors))
                    t.gameObject.SetActive(enabled);

            // Evita sovrapposizioni tra alettone GT opzionale e spoiler lip di serie
            if (moduleName == OptSpoiler)
            {
                var stock = FindPart(visual, StockSpoiler);
                if (stock != null) stock.gameObject.SetActive(!enabled);
            }
            else if (moduleName == StockSpoiler && enabled)
            {
                var gt = FindPart(visual, OptSpoiler);
                if (gt != null) gt.gameObject.SetActive(false);
            }
            return true;
        }

        /// <summary>Alterna un modulo visivo e restituisce il nuovo stato (true = visibile).</summary>
        public static bool ToggleModule(Transform visual, string moduleName)
        {
            var part = FindPart(visual, moduleName);
            if (part == null) return false;
            bool next = !part.gameObject.activeSelf;
            SetModule(visual, moduleName, next);
            return next;
        }

        /// <summary>Verifica se il modello possiede il modulo specificato.</summary>
        public static bool HasModule(Transform visual, string moduleName) => FindPart(visual, moduleName) != null;

        /// <summary>Verifica se il modulo specificato esiste ed è attualmente visibile.</summary>
        public static bool IsModuleActive(Transform visual, string moduleName)
        {
            var part = FindPart(visual, moduleName);
            return part != null && part.gameObject.activeSelf;
        }

        /// <summary>Elenca tutti i sotto-moduli presenti nel modello 3D del veicolo.</summary>
        public static List<string> ListModules(Transform visual)
        {
            var list = new List<string>();
            if (visual == null) return list;
            foreach (Transform t in visual.GetComponentsInChildren<Transform>(true))
            {
                if (t == visual || t.GetComponent<MeshFilter>() == null) continue;
                list.Add(t.name);
            }
            return list;
        }

        static Transform FindPart(Transform visual, string name)
        {
            if (visual == null || string.IsNullOrEmpty(name)) return null;
            foreach (Transform t in visual.GetComponentsInChildren<Transform>(true))
            {
                if (t != visual && t.name == name)
                    return t;
            }
            return null;
        }
    }
}
