using System.Collections.Generic;
using Salento.Core;
using UnityEngine;
using UnityEngine.AI;

namespace Salento.World
{
    /// <summary>
    /// I pedoni e i personaggi delle missioni camminano sulla NavMesh (Ped.PathDirection):
    /// quindi ne costruiamo una a runtime attorno al giocatore, aggiornandola quando si sposta.
    /// </summary>
    public class SalentoNavMesh : MonoBehaviour
    {
        public float areaSize = 500f;
        public float rebuildDistance = 180f;
        public float checkInterval = 2f;

        NavMeshData m_data;
        NavMeshDataInstance m_instance;
        readonly List<NavMeshBuildSource> m_sources = new List<NavMeshBuildSource>();
        AsyncOperation m_op;
        Vector3? m_lastCenter;

        void Start()
        {
            m_data = new NavMeshData(0);
            m_instance = NavMesh.AddNavMeshData(m_data);
            InvokeRepeating(nameof(Tick), 1f, checkInterval);
        }

        void OnDestroy()
        {
            m_instance.Remove();
        }

        void Tick()
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt) return;
            if (m_op != null && !m_op.isDone) return;

            Transform focus = Ped.Instance != null ? Ped.Instance.transform : (Camera.main != null ? Camera.main.transform : null);
            if (focus == null) return;

            Vector3 c = focus.position;
            if (!world.IsOnLand(c)) return; // in mare aperto o in barca non ricostruire la NavMesh sull'acqua vuota
            if (m_lastCenter.HasValue && Vector3.Distance(m_lastCenter.Value, c) < rebuildDistance) return;
            m_lastCenter = c;

            if (m_sources.Count == 0)
                NavMeshBuilder.CollectSources(world.transform, ~0, NavMeshCollectGeometry.PhysicsColliders, 0,
                    new List<NavMeshBuildMarkup>(), m_sources);

            var settings = NavMesh.GetSettingsByID(0);
            settings.minRegionArea = 10f;
            m_op = NavMeshBuilder.UpdateNavMeshDataAsync(m_data, settings, m_sources,
                new Bounds(new Vector3(c.x, 0, c.z), new Vector3(areaSize, 60f, areaSize)));
        }
    }
}
