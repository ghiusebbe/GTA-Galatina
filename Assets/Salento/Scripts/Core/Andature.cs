using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>Un modo di camminare e di stare fermi: clip in Personaggi/Clip e velocità vere, misurate sulla registrazione.</summary>
    [Serializable]
    public class Andatura
    {
        public string id, nome;
        /// <summary>Le clip che prendono il posto di Gesto_Fermo_Loop, Walk_Loop, Jog/Sprint e Gesto_Parla_Loop (vuoto = resta quella di sempre).</summary>
        public string fermo, passo, corsa, parla;
        /// <summary>Metri al secondo a cui la clip va senza che i piedi pattinino.</summary>
        public float velocita = 1.6f, velocitaCorsa;
        /// <summary>Quanti passi doppi ci sono nella clip: più di uno per chi cammina a caso (ubriaco, inseguito).</summary>
        public int giri = 1;

        public bool HaCorsa => !string.IsNullOrEmpty(corsa) && velocitaCorsa > 0f;

        const float Passo = 1.6f, Corsetta = 3.2f;    // le soglie di "A piedi" in Editor/PersonaAnimator.cs

        /// <summary>Dalla velocità vera al parametro "Speed": alla velocità di questa andatura si deve vedere tutta la sua clip, non una via di mezzo.</summary>
        public float Parametro(float v)
        {
            if (v <= velocita) return Passo * v / velocita;
            float fine = HaCorsa ? velocitaCorsa : Corsetta;
            // la clip lunga di chi cammina a caso non si mescola con la corsetta: durano troppo diverse e andrebbe al rallentatore
            if (v >= fine || giri > 1) return HaCorsa ? Corsetta : Mathf.Max(v, Corsetta);
            return Mathf.Lerp(Passo, Corsetta, (v - velocita) / (fine - velocita));
        }
    }

    /// <summary>
    /// Le andature di andature.json (le scrive Tools/andature_100style.py dal dataset 100STYLE). Ogni andatura è il controller di tutti
    /// con tre o quattro clip cambiate: uno solo per andatura, lo condividono tutti quelli che camminano così. Le donne senza un'andatura
    /// hanno il loro, con la loro posa ferma. La posa di guardia (Idle_Loop, vedi Ped.InGuardia) non cambia mai: su quella è fatta la mira.
    /// </summary>
    public static class Andature
    {
        [Serializable] class Tabella { public List<Andatura> andature = new List<Andatura>(); }

        static List<Andatura> s_tutte;
        static readonly Dictionary<string, AnimatorOverrideController> s_controller = new Dictionary<string, AnimatorOverrideController>();
        static RuntimeAnimatorController s_base;

        public static IReadOnlyList<Andatura> Tutte
        {
            get
            {
                if (s_tutte != null) return s_tutte;
                var ta = Resources.Load<TextAsset>("Salento/andature");
                try { s_tutte = ta != null ? JsonUtility.FromJson<Tabella>(ta.text).andature : null; }
                catch (Exception e) { Debug.LogWarning("[Salento] Errore lettura andature.json: " + e.Message); }
                return s_tutte ??= new List<Andatura>();
            }
        }

        /// <summary>null (cioè la camminata di sempre) se l'id è vuoto, "normale" o non c'è.</summary>
        public static Andatura Trova(string id)
        {
            if (string.IsNullOrEmpty(id)) return null;
            foreach (var a in Tutte) if (a.id == id) return a;
            return null;
        }

        /// <summary>Come cammina chi ha addosso quell'umore (i "mood" delle battute); null = come sempre.</summary>
        public static Andatura DaUmore(string umore)
        {
            switch (umore)
            {
                case "arrabbiato": return Trova("arrabbiato");
                case "triste":
                case "disperato": return Trova("triste");
                case "felice": return Trova("felice");
                case "paura": return Trova("inseguito");
                default: return null;
            }
        }

        /// <summary>Mette sull'Animator il controller di quell'andatura. Falso se non serve o se il modello non usa il controller di tutti.
        /// Cambiare con uno che ha la stessa base non fa ripartire la macchina a stati.</summary>
        public static bool Metti(Animator anim, Andatura a, bool donna)
        {
            if (anim == null) return false;
            if (s_base == null) s_base = Resources.Load<RuntimeAnimatorController>("Salento/Personaggi/Personaggio");
            var ora = anim.runtimeAnimatorController;
            if (s_base == null || (ora != s_base && !s_controller.ContainsValue(ora as AnimatorOverrideController))) return false;
            bool lei = donna && (a == null || string.IsNullOrEmpty(a.fermo));
            RuntimeAnimatorController nuovo = a != null || lei ? Controller(a, lei) : s_base;
            if (ora == nuovo) return false;
            anim.runtimeAnimatorController = nuovo;
            return true;
        }

        static AnimatorOverrideController Controller(Andatura a, bool lei)
        {
            string id = (a != null ? a.id : "normale") + (lei ? Gesti.Lei : "");
            if (s_controller.TryGetValue(id, out var c) && c != null) return c;
            c = new AnimatorOverrideController(s_base) { name = "Andatura " + id };
            var coppie = new List<KeyValuePair<AnimationClip, AnimationClip>>();
            c.GetOverrides(coppie);
            for (int i = 0; i < coppie.Count; i++)
            {
                var clip = Clip(coppie[i].Key != null ? coppie[i].Key.name : null, a, lei);
                if (clip != null) coppie[i] = new KeyValuePair<AnimationClip, AnimationClip>(coppie[i].Key, clip);
            }
            c.ApplyOverrides(coppie);
            return s_controller[id] = c;
        }

        static AnimationClip Clip(string vecchia, Andatura a, bool lei)
        {
            string nuova;
            switch (vecchia)
            {
                case "Gesto_Fermo_Loop": nuova = lei ? "Gesto_Fermo_lei_Loop" : a?.fermo; break;
                case "Walk_Loop": nuova = a?.passo; break;
                case "Jog_Fwd_Loop":
                case "Sprint_Loop": nuova = a != null && a.HaCorsa ? a.corsa : null; break;
                case "Gesto_Parla_Loop": nuova = a?.parla; break;
                default: return null;
            }
            return string.IsNullOrEmpty(nuova) ? null : Resources.Load<AnimationClip>("Salento/Personaggi/Clip/" + nuova);
        }
    }
}
