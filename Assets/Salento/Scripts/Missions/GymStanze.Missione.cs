using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La Gym: le missioni finte (gym_scene.json). Quella coi passi in fila accende sul muro la lampada di ogni passo riuscito, e rossa quella
    /// dove si è fermata; quella da perdere apposta controlla "Riprova". Finita la prova torna l'ora che c'era.
    /// </summary>
    public partial class GymStanze
    {
        const string Passi = "gym_passi", DaPerdere = "gym_riprova";

        MissionData m_finta;        // quella partita da un totem, finché non è finita del tutto (compresa la schermata di "Riprova")
        int m_passo;                // fin dove è arrivata
        bool m_riprovava;
        float m_oraPrima;

        void Comincia(MissionData scena)
        {
            m_finta = scena;
            m_oraPrima = SalentoAtmosphere.Instance.Hours;
            m_passo = 0;
            m_riprovava = false;
            if (scena.id == Passi) SpegniPassi();
            MissionManager.Instance.StartMission(scena);
        }

        void GuardaMissione()
        {
            if (m_finta == null) return;
            var mm = MissionManager.Instance;
            if (mm.ActiveMission == m_finta)
            {
                if (m_riprovava && !mm.Riprovo)
                {
                    m_riprovava = false;
                    m_passo = 0;
                    if (m_finta.id == Passi) SpegniPassi();
                    if (m_finta.id == DaPerdere)
                    {
                        Lampada("riprova", "verde");
                        Di("Riprova: si ricomincia da qui, con la vita piena e l'arma di prima", Hud.Verde, 6f);
                    }
                }
                if (m_finta.id != Passi) return;
                for (; m_passo < mm.Passo && m_passo < m_finta.steps.Count; m_passo++) Lampada("passo_" + m_finta.steps[m_passo].type, "verde");
                return;
            }
            if (mm.Riprovo) { m_riprovava = true; return; }
            bool riuscita = mm.Finita != null && mm.Finita.compiuta;
            if (m_finta.id == Passi && m_passo < m_finta.steps.Count)
            {
                // l'ultimo passo finisce insieme alla missione: qui si vede se è andata bene o dove si è fermata
                if (riuscita) for (; m_passo < m_finta.steps.Count; m_passo++) Lampada("passo_" + m_finta.steps[m_passo].type, "verde");
                else Lampada("passo_" + m_finta.steps[m_passo].type, "accesa_no");
            }
            if (mm.Finita != null || MissionHUD.Instance != null && MissionHUD.Instance.FermoAFineMissione) return;      // c'è ancora la schermata: si può riprovare
            m_finta = null;
            Ora(m_oraPrima);
        }

        static void Lampada(string id, string colore)
        {
            if (Gym.Oggetti.TryGetValue("luce_" + id, out var luce)) luce.GetComponent<Renderer>().sharedMaterial = Gym.Materiale(SalentoWorld.Instance.Materials, colore);
        }

        /// <summary>Le lampade della stanza tornano grigie.</summary>
        void SpegniPassi()
        {
            foreach (var id in Gym.Oggetti.Keys)
                if (id.StartsWith("luce_passo_") || id == "luce_riprova") Lampada(id.Substring(5), "spenta");
        }
    }
}
