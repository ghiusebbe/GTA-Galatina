using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>Un gesto: l'id è lo stato del controller da dare a Ped.Gesto.</summary>
    [Serializable]
    public class GestoDialogo
    {
        public string id, nome, clip;
        /// <summary>"parla" e "ascolta" si ripetono finché serve, "mossa" si fa una volta e basta. "attesa" = quello che fa ogni tanto chi sta fermo;
        /// "posa" = la clip di uno stato fatto in Editor/PersonaAnimator.cs; "fermo" = come sta chi non fa niente: è dentro "A piedi", non è uno stato.</summary>
        public string chi;
        /// <summary>L'umore della battuta (i "mood"); per chi ascolta quello di chi parla, per una mossa che cosa vuol dire: si, no, boh, sorpreso. Vuoto = tono normale.</summary>
        public string umore;
        /// <summary>Secondi, per quello che si fa una volta sola.</summary>
        public float durata;

        public bool DiDonna => id.EndsWith(Gesti.Lei);
        public bool Mossa => chi == "mossa";
    }

    /// <summary>I gesti di gesti.json (li scrive Tools/gesti_rocketbox.py) e chi li sceglie: mai due volte di fila lo stesso.</summary>
    public static class Gesti
    {
        [Serializable] class Tabella { public List<GestoDialogo> gesti = new List<GestoDialogo>(); }

        public const string Lei = "_lei";
        static List<GestoDialogo> s_tutti;
        static readonly List<GestoDialogo> s_buoni = new List<GestoDialogo>();

        public static IReadOnlyList<GestoDialogo> Tutti
        {
            get
            {
                if (s_tutti != null) return s_tutti;
                var ta = Resources.Load<TextAsset>("Salento/gesti");
                try { s_tutti = ta != null ? JsonUtility.FromJson<Tabella>(ta.text).gesti : null; }
                catch (Exception e) { Debug.LogWarning("[Salento] Errore lettura gesti.json: " + e.Message); }
                return s_tutti ??= new List<GestoDialogo>();
            }
        }

        public static GestoDialogo Trova(string id)
        {
            foreach (var g in Tutti) if (g.id == id) return g;
            return null;
        }

        /// <summary>Lo stesso gesto fatto da una donna, se c'è; ogni altro stato del controller torna com'è.</summary>
        public static string Per(string id, bool donna) => donna && id != null && Trova(id + Lei) != null ? id + Lei : id;

        /// <summary>Come sta chi ascolta, con quel tono di chi parla ("" o "arrabbiato"). null = resta fermo com'è: chi ha un modo suo di starci (il vecchio un
        /// po' curvo, don Totò con le mani dietro) ascolta così.</summary>
        public static string ComeAscolta(Ped p, string tono = "", string prima = null) =>
            tono == "" && p.FermoAModoSuo ? null : Scegli("ascolta", tono, p.Donna, prima);

        /// <summary>Un gesto a caso di quel tipo e di quell'umore, diverso da "prima" se ce n'è più di uno. null se non ce ne sono.</summary>
        public static string Scegli(string chi, string umore, bool donna, string prima = null)
        {
            s_buoni.Clear();
            Raccogli(chi, umore, donna);
            if (s_buoni.Count == 0 && donna) Raccogli(chi, umore, false);
            if (s_buoni.Count > 1) s_buoni.RemoveAll(g => g.id == prima);
            return s_buoni.Count > 0 ? s_buoni[UnityEngine.Random.Range(0, s_buoni.Count)].id : null;
        }

        static void Raccogli(string chi, string umore, bool donna)
        {
            foreach (var g in Tutti)
                if (g.chi == chi && (g.umore ?? "") == (umore ?? "") && g.DiDonna == donna) s_buoni.Add(g);
        }
    }
}
