using Salento.Missions;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Chi supera lo stesso il confine (World/Confine.cs): saltando una rete, a nuoto, col paracadute. Prima un avviso, poi lo
    /// schermo si fa nero e ci si ritrova sulla strada più vicina, con l'auto se la si stava guidando.
    /// </summary>
    public class FuoriMappa : MonoBehaviour
    {
        const float Tolleranza = 12f;      // metri oltre la linea prima di dire qualcosa
        const float Subito = 150f;         // più lontano di così si torna senza aspettare
        const float Attesa = 3.5f;         // secondi per tornare indietro da soli
        const float InAria = 3f;

        float m_fuoriDa = -1f, m_ultimoAvviso = -100f;

        void Start() => InvokeRepeating(nameof(Tick), 1.5f, 0.25f);

        void Tick()
        {
            var world = SalentoWorld.Instance;
            var io = Ped.Instance;
            var attivita = SalentoActivities.Instance;
            // le barche e gli aerei girano da soli; chi è ancora in aria si riporta quando tocca terra
            if (!Confine.Attivo || world == null || !world.IsBuilt || io == null || io.IsDead || io.IsInBoat || io.IsInPlane || attivita == null || attivita.IsOpen
                || PlayerController.UiOpen || PlayerController.CutsceneActive || PlayerController.Seduto || SalentoGame.InArresto) { m_fuoriDa = -1f; return; }

            Vector3 p = io.transform.position;
            float oltre = Confine.Oltre(p);
            if (oltre < Tolleranza) { m_fuoriDa = -1f; return; }
            if (!io.IsInVehicle && !io.IsSwimming && p.y - Rilievo.Quota(p) > InAria) return;

            if (m_fuoriDa < 0f)
            {
                m_fuoriDa = Time.time;
                if (Time.time - m_ultimoAvviso > 8f && MissionManager.Instance != null)
                {
                    m_ultimoAvviso = Time.time;
                    MissionManager.Instance.ShowBigMessage("Fine della strada", "Di qua non si va da nessuna parte: torna indietro");
                }
            }
            if (oltre < Subito && Time.time - m_fuoriDa < Attesa) return;
            m_fuoriDa = -1f;
            Riporta(world, attivita, p, io.IsSwimming);
        }

        static void Riporta(SalentoWorld world, SalentoActivities attivita, Vector3 p, bool mare)
        {
            if (!StradaVicina(world, p, out var dove)) dove = world.FindFreeSpot(p + Confine.VersoDentro(p) * (Confine.Oltre(p) + 60f), 0.8f, 200f);
            var paese = world.GetNearestTown(dove, out _);
            attivita.Riporta(mare ? "Di là è solo mare: si torna verso" : "Di là sono solo campi: si torna verso", paese != null ? paese.name : "casa", dove);
        }

        /// <summary>L'incrocio o la curva più vicini, ben dentro la mappa. Si cerca una volta sola, a schermo quasi nero.</summary>
        static bool StradaVicina(SalentoWorld world, Vector3 p, out Vector3 dove)
        {
            dove = p;
            var rete = TrafficManager.Network;
            if (rete == null) return false;
            float meglio = float.MaxValue;
            foreach (var n in rete.nodes)
            {
                if (n.edges.Count == 0 || n.ponte) continue;
                float dx = n.pos.x - p.x, dz = n.pos.z - p.z, d = dx * dx + dz * dz;
                if (d >= meglio || Confine.Oltre(n.pos) > -25f || !world.IsOnLand(n.pos)) continue;
                meglio = d;
                dove = n.pos;
            }
            return meglio < float.MaxValue;
        }
    }
}
