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
        public float areaSize = 520f;
        public float rebuildDistance = 120f;
        public float checkInterval = 1.2f;

        NavMeshData m_data;
        NavMeshDataInstance m_instance;
        readonly List<NavMeshBuildSource> m_sources = new List<NavMeshBuildSource>();
        AsyncOperation m_op;
        Vector3? m_lastCenter;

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

        void CollectCleanSources(SalentoWorld world)
        {
            m_sources.Clear();
            var raw = new List<NavMeshBuildSource>();
            NavMeshBuilder.CollectSources(world.transform, ~0, NavMeshCollectGeometry.PhysicsColliders, 0,
                new List<NavMeshBuildMarkup>(), raw);
            for (int i = 0; i < raw.Count; i++)
            {
                var src = raw[i];
                // Esclude fondale marino e confini periferici dalla NavMesh camminabile
                if (src.component != null)
                {
                    string n = src.component.gameObject.name;
                    if (n == "Fondale" || n == "Confini") continue;
                }
                m_sources.Add(src);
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

            if (m_lastCenter.HasValue && Vector3.Distance(m_lastCenter.Value, c) < rebuildDistance) return;
            m_lastCenter = c;

            if (m_sources.Count == 0)
                CollectCleanSources(world);

            var settings = NavMesh.GetSettingsByID(0);
            settings.minRegionArea = 10f;
            // Fascia verticale [-1.2 m .. +2.0 m]: include il suolo e i muri alla base (ostacoli), esclude tetti e fondale!
            m_op = NavMeshBuilder.UpdateNavMeshDataAsync(m_data, settings, m_sources,
                new Bounds(new Vector3(c.x, 0.4f, c.z), new Vector3(areaSize, 3.2f, areaSize)));
        }
    }
}
