using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Salento.Core;

namespace Salento.Missions
{
    /// <summary>
    /// Il corpo di chi sta in scena: chi parla gesticola secondo l'umore, chi ascolta sposta il peso e ogni tanto annuisce.
    /// I gesti sono quelli di gesti.json (Core/Gesti.cs), pochi e misurati; quelli decisi dalle "actions" della battuta vincono sempre.
    /// </summary>
    public partial class MissionManager
    {
        /// <summary>Chi sta facendo un gesto scelto da qui, e quale.</summary>
        readonly Dictionary<Ped, string> m_sceneGesto = new Dictionary<Ped, string>();
        /// <summary>Chi sta finendo una mossa, e che cosa fa dopo (null = torna fermo come sta sempre).</summary>
        readonly Dictionary<Ped, (float quando, string stato)> m_scenePoi = new Dictionary<Ped, (float quando, string stato)>();
        /// <summary>Chi sta in una posa chiesta dalla missione (braccia conserte, telefono...).</summary>
        readonly Dictionary<Ped, string> m_scenePosa = new Dictionary<Ped, string>();
        /// <summary>Chi ha un'azione in questa battuta: il suo corpo è già occupato.</summary>
        readonly HashSet<Ped> m_sceneAgisce = new HashSet<Ped>();

        const float Dissolvenza = 0.35f;         // da un gesto all'altro: più corta si vede lo scatto delle braccia

        /// <summary>Uno stato in cui si resta finché non succede altro (gli altri finiscono da soli).</summary>
        static bool RestaInPosa(string stato)
        {
            switch (stato)
            {
                case "Telefono": case "Braccia": case "Fuma": case "Gesticola": case "Guarda": case "Riparati": case "Arrabbiato":
                case "Triste": case "Disperato": case "Ride": case "Implora": case "No": case "Accovacciato": return true;
                default: var g = Gesti.Trova(stato); return g != null && !g.Mossa;
            }
        }

        /// <summary>Chi parla lascia la posa che aveva, ma non posa il telefono, non butta la sigaretta e non esce dal riparo.</summary>
        static bool ParlaInPosa(string stato) => stato == "Telefono" || stato == "Fuma" || stato == "Riparati" || stato == "Accovacciato";

        bool LiberoDiMuoversi(Ped p, bool parla)
        {
            if (p == null || p.IsDead || p.IsInCraft || p.ATerra || p.IsSwimming || p.Armato || m_passeggeri.Contains(p)) return false;
            if (m_sceneWalk.ContainsKey(p) || m_sceneAgisce.Contains(p)) return false;
            return !m_scenePosa.TryGetValue(p, out var posa) || (parla && !ParlaInPosa(posa));
        }

        void FaiGesto(Ped p, string stato)
        {
            m_scenePoi.Remove(p);
            if (stato == null) { SmettiGesto(p); return; }
            m_scenePosa.Remove(p);
            m_sceneGesto[p] = stato;
            p.Gesto(stato, 0f, Dissolvenza);
        }

        /// <summary>Una mossa che si fa una volta, e prima che finisca riprende a parlare o ad ascoltare.</summary>
        void FaiMossa(Ped p, string mossa, string poi)
        {
            FaiGesto(p, mossa);
            var g = Gesti.Trova(mossa);
            if (g != null && g.Mossa) m_scenePoi[p] = (Time.time + g.durata * 0.9f - Dissolvenza, poi);   // al 90% il controller lo rimetterebbe fermo
        }

        void SeguiGesti()
        {
            if (m_scenePoi.Count == 0) return;
            foreach (var kv in m_scenePoi.ToList())
            {
                if (Time.time < kv.Value.quando) continue;
                m_scenePoi.Remove(kv.Key);
                if (LiberoDiMuoversi(kv.Key, false)) FaiGesto(kv.Key, kv.Value.stato);
            }
        }

        void SmettiGesto(Ped p)
        {
            m_scenePoi.Remove(p);
            if (!m_sceneGesto.Remove(p) || p == null || p.IsDead || p.IsInCraft || p.ATerra) return;
            p.Gesto("A piedi", 0f, Dissolvenza);
        }

        /// <summary>Con la pistola in pugno non si gesticola: per la scena Uccio la mette in tasca, se fra quelli che parlano nessuno è armato.</summary>
        void MetteViaLArma(Ped p, List<DialogueLine> battute)
        {
            if (p != null) p.ArmaVia = !battute.Exists(l => { var q = SpeakerPed(l.speaker); return q != null && q != p && !q.IsDead && q.Armato; });
        }

        void SmettonoTutti()
        {
            if (m_playerPed != null) m_playerPed.ArmaVia = false;
            foreach (var p in m_sceneGesto.Keys.ToList()) SmettiGesto(p);
            DimenticaGesti();
        }

        void DimenticaGesti()
        {
            m_sceneGesto.Clear();
            m_scenePoi.Clear();
            m_scenePosa.Clear();
            m_sceneAgisce.Clear();
        }

        void ParlaColCorpo(Ped p, DialogueLine line, string umore, bool continua)
        {
            p.IsTalking = true;                                       // se il gesto non c'è, le chiacchiere di sempre
            m_sceneGesto.TryGetValue(p, out var prima);
            var g = prima != null ? Gesti.Trova(prima) : null;
            if (string.IsNullOrEmpty(umore))
            {
                string cenno = Cenno(line.text);
                if (cenno != null) { FaiMossa(p, Gesti.Scegli("mossa", cenno, p.Donna, prima), Gesti.Scegli("parla", "", p.Donna)); return; }
                if (g != null && line.Durata < 1.8f) return;          // «Torino.»: non c'è il tempo di alzare una mano
                // due battute di fila con lo stesso tono: spesso va avanti col gesto che stava facendo
                if (continua && g != null && g.chi == "parla" && string.IsNullOrEmpty(g.umore) && Random.value < 0.5f) return;
                // le dita a pigna: ogni tanto, se no è una macchietta
                FaiGesto(p, Random.value < 0.1f ? "Gesticola" : Gesti.Scegli("parla", "", p.Donna, prima));
                return;
            }
            string mossa = Gesti.Scegli("mossa", umore == "disgusto" ? "no" : umore, p.Donna, prima);
            if (mossa != null) FaiMossa(p, mossa, Gesti.Scegli("parla", "", p.Donna));
            else if (umore == "felice" && Random.value < 0.5f) FaiGesto(p, Gesti.Scegli("parla", "", p.Donna, prima));   // non si ride a ogni battuta allegra: basta la faccia
            else FaiGesto(p, Gesti.Scegli("parla", umore, p.Donna, prima) ?? Gesti.Scegli("parla", "", p.Donna, prima));
        }

        void AscoltaColCorpo(Ped p, string umore)
        {
            m_sceneGesto.TryGetValue(p, out var prima);
            var g = prima != null ? Gesti.Trova(prima) : null;
            if (g != null && g.umore == "triste") return;             // resta a testa bassa
            string tono = umore == "arrabbiato" ? "arrabbiato" : "";
            if (g != null && g.chi == "ascolta" && (g.umore ?? "") == tono) return;
            FaiGesto(p, Gesti.ComeAscolta(p, tono, prima));
        }

        /// <summary>A metà battuta chi ascolta fa sì con la testa, una volta su tre. Se poi risponde "no", lo dice prima con la testa.</summary>
        string CennoDiChiAscolta(DialogueLine line, string umore, Ped ls, DialogueLine dopo)
        {
            if (ls == null || line.Durata < 2.5f) return null;
            bool risponde = dopo != null && SpeakerPed(dopo.speaker) == ls;
            string cenno = risponde ? Cenno(dopo.text) : null;
            if (cenno != null) return Random.value < 0.6f ? cenno : null;
            string tonoDopo = risponde ? (!string.IsNullOrEmpty(dopo.mood) ? dopo.mood : UmoreDaNota(dopo.nota)) : null;
            bool tranquilli = (string.IsNullOrEmpty(umore) || umore == "felice") && (string.IsNullOrEmpty(tonoDopo) || tonoDopo == "felice");
            return tranquilli && !line.text.TrimEnd().EndsWith("?") && Random.value < 0.33f ? "si" : null;
        }

        static readonly string[] s_si = { "sine", "si", "certu", "certo", "va bonu", "va bene", "d'accordu", "d'accordo", "giustu" };
        static readonly string[] s_no = { "no", "none" };
        static readonly string[] s_boh = { "boh", "mah", "nu lu sacciu", "nu sacciu", "none lu sacciu", "non lo so" };

        /// <summary>Una battuta che comincia con un sì, un no o un boh si dice anche con la testa e con le spalle.</summary>
        static string Cenno(string testo)
        {
            string t = Norm(testo).Replace('\u2019', '\'').TrimStart(' ', '\u00AB', '"', '.', '\u2026');
            return Comincia(t, s_boh) ? "boh" : Comincia(t, s_si) ? "si" : Comincia(t, s_no) ? "no" : null;
        }

        static bool Comincia(string t, string[] parole)
        {
            foreach (var p in parole)
                if (t.StartsWith(p, System.StringComparison.Ordinal) && (t.Length == p.Length || ".,!?;:\u2026".IndexOf(t[p.Length]) >= 0)) return true;
            return false;
        }
    }
}
