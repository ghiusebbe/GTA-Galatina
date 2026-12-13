using System.Collections.Generic;
using Salento.Core;
using UnityEngine;
using UnityEngine.AI;

namespace Salento.World
{
    /// <summary>
    /// NavMesh dinamica a runtime attorno al giocatore per pedoni e personaggi di missione.
    /// Esclude fondale marino (-3.5 m) e tetti degli edifici tramite fascia Y mirata,
    /// si aggiorna con margine ampio (anche avvicinandosi alla costa in barca) e rilascia le risorse in OnDestroy.
    /// </summary>
    public class SalentoNavMesh : MonoBehaviour
    {
        // 360 m bastano: i pedoni vivono entro 160 m dal giocatore (PedestrianManager)
        public float areaSize = 360f;
        public float rebuildDistance = 100f;
        public float checkInterval = 1.2f;

        NavMeshData m_data;
        NavMeshDataInstance m_instance;
        readonly List<NavMeshBuildSource> m_sources = new List<NavMeshBuildSource>();
        AsyncOperation m_op;
        Vector3? m_lastCenter;
        int m_geometryVersion = -1;

        void Start()
        {
            m_data = new NavMeshData(0);
            m_instance = NavMesh.AddNavMeshData(m_data);
            InvokeRepeating(nameof(Tick), 0.15f, checkInterval);
        }

        void OnDestroy()
        {
            CancelInvoke(nameof(Tick));
            if (m_instance.valid) m_instance.Remove();
            if (m_data != null)
            {
                SalentoWorld.SafeDestroy(m_data);
                m_data = null;
            }
        }

        void Tick()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;
            if (m_op != null && !m_op.isDone) return;

            Transform focus = Ped.Instance != null ? Ped.Instance.transform : (Camera.main != null ? Camera.main.transform : null);
            if (focus == null) return;

            Vector3 c = focus.position;
            if (!world.IsOnLand(c))
            {
                // Se il giocatore arriva in barca vicino a un paese costiero (< 180 m), prepara comunque la NavMesh a riva!
                var nearTown = world.GetNearestTown(c, out float dTown);
                if (nearTown == null || dTown > nearTown.radius + 180f) return;
                c = world.GetTownCenter(nearTown.id);
            }

            // un paese caricato o scaricato: si rileggono le collisioni e si rifà la NavMesh
            if (world.GeometryVersion != m_geometryVersion)
            {
                m_geometryVersion = world.GeometryVersion;
                m_sources.Clear();
                m_lastCenter = null;
            }

            if (m_lastCenter.HasValue && Vector3.Distance(m_lastCenter.Value, c) < rebuildDistance) return;
            m_lastCenter = c;

            // suolo piatto + piante delle case + ingombri dei monumenti: leggere le facciate dettagliate costava
            // 200-300 ms per pezzo di NavMesh e fermava la fisica (Physics.Simulate) per secondi nei paesi densi
            world.CollectNavSources(m_sources, c, areaSize, out Vector2 quote);

            var settings = NavMesh.GetSettingsByID(0);
            settings.minRegionArea = 10f;
            // misurato il 13/12/2026 viaggiando verso Lecce: ogni rifacimento (ogni 100 m) era uno scatto da 0,29 s, perché i
            // suoi calcoli tengono occupati i core e la fisica li aspetta. Celle da 33 cm invece di 17: un quarto del lavoro,
            // e per far camminare i pedoni nei vicoli bastano.
            settings.overrideVoxelSize = true;
            settings.voxelSize = 0.33f;
            settings.overrideTileSize = true;
            settings.tileSize = 128;
            // Fascia verticale: da 1.2 m sotto il punto più basso del suolo a 2 m sopra il più alto (le sorgenti sono solo
            // suolo, piante delle case e ingombri dei monumenti: niente tetti né fondale)
            m_op = NavMeshBuilder.UpdateNavMeshDataAsync(m_data, settings, m_sources,
                new Bounds(new Vector3(c.x, (quote.x + quote.y) * 0.5f + 0.4f, c.z), new Vector3(areaSize, quote.y - quote.x + 3.2f, areaSize)));
        }
    }
}
