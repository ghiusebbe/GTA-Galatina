using System.Collections.Generic;
using Salento.Missions;
using SanAndreasUnity.UI;
using Salento.World;
using SanAndreasUnity.Behaviours;
using SanAndreasUnity.Behaviours.Vehicles;
using SanAndreasUnity.Net;
using UGameCore.Utilities;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Salento
{
    /// <summary>
    /// Punto d'ingresso: quando viene caricata la scena "Salento" crea il mondo, il gestore delle missioni,
    /// l'HUD e imposta il punto di partenza del giocatore (la stazione di Galatina).
    /// Non serve toccare il codice originale di SanAndreasUnity.
    /// </summary>
    public static class SalentoBootstrap
    {
        public const string SceneName = "Salento";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Init()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
        }

        static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            bool isSalento = scene.name == SceneName;

            if (SpawnManager.Instance != null)
                SpawnManager.Instance.SpawnHandler = isSalento ? new SalentoSpawnHandler() : null;

            // minimappa e pedoni del motore sono fatti per San Andreas: nella scena Salento li sostituiamo
            if (MiniMap.Instance != null)
                MiniMap.Instance.gameObject.SetActive(!isSalento);
            var npcSpawner = Object.FindObjectOfType<NPCPedSpawner>(true);
            if (npcSpawner != null)
                npcSpawner.enabled = !isSalento;

            if (!isSalento) return;
            if (Object.FindObjectOfType<SalentoWorld>() != null) return; // già presente nella scena

            var go = new GameObject("Salento Systems");
            SceneManager.MoveGameObjectToScene(go, scene);
            go.AddComponent<SalentoWorld>();
            go.AddComponent<SalentoNavMesh>();
            go.AddComponent<MissionManager>();
            go.AddComponent<MissionHUD>();
            go.AddComponent<ParkedVehicles>();
            go.AddComponent<TrafficManager>();
            go.AddComponent<PedestrianManager>();
            go.AddComponent<SalentoMinimap>();
        }
    }

    /// <summary>Fa nascere il giocatore al punto di partenza della storia.</summary>
    public class SalentoSpawnHandler : SpawnHandler
    {
        public override bool GetSpawnPosition(Player player, out TransformDataStruct transformData)
        {
            var world = SalentoWorld.Instance;
            if (world == null || !world.IsBuilt)
            {
                transformData = new TransformDataStruct();
                return false;
            }

            world.TryGetPoi(world.Data.startPoi, out Vector3 pos, out Quaternion rot);
            pos = world.FindFreeSpot(pos, 0.8f);
            if (Player.AllPlayersList.Count > 1)
                pos += new Vector3(UnityEngine.Random.Range(-6f, 6f), 0, UnityEngine.Random.Range(-6f, 6f));
            transformData = new TransformDataStruct(pos + Vector3.up * 1.2f, rot);
            return true;
        }
    }

    /// <summary>
    /// Qualche auto parcheggiata nei paesi vicino al giocatore (modelli presi dai file di gioco).
    /// Gli id sono quelli di San Andreas: 462 è lo scooter, 478 il pick-up da campagna, ecc.
    /// </summary>
    public class ParkedVehicles : MonoBehaviour
    {
        public int perTown = 6;
        public float activationDistance = 450f;
        public int[] models = { 462, 478, 410, 436, 466, 516, 543, 549, 422, 418, 404 };

        readonly HashSet<string> m_spawnedTowns = new HashSet<string>();

        void Start() => InvokeRepeating(nameof(Tick), 3f, 3f);

        void Tick()
        {
            var world = SalentoWorld.Instance;
            var ped = Ped.Instance;
            if (!NetStatus.IsServer || world == null || !world.IsBuilt || ped == null || !Loader.HasLoaded) return;

            foreach (var town in world.Data.towns)
            {
                Vector3 c = world.GetTownCenter(town.id);
                float dist = Vector3.Distance(c, ped.transform.position);
                // il motore elimina i veicoli oltre 250 m: quando ti allontani il paese va "riempito" di nuovo
                if (dist > activationDistance + town.radius + 300f) m_spawnedTowns.Remove(town.id);
                if (m_spawnedTowns.Contains(town.id)) continue;
                if (dist > activationDistance + town.radius) continue;
                m_spawnedTowns.Add(town.id);

                var rng = new System.Random(SalentoWorld.Hash(town.id) + 7);
                int placed = 0;
                for (int i = 0; i < perTown * 10 && placed < perTown; i++)
                {
                    float a = (float)rng.NextDouble() * 360f, d = (float)rng.NextDouble() * town.radius * 0.7f;
                    Vector3 p = c + Quaternion.Euler(0, a, 0) * Vector3.forward * d;
                    if (!IsFreeSpot(p)) continue;
                    int model = Missions.VehicleCatalog.RandomParkedModel(rng, models[rng.Next(models.Length)]);
                    Quaternion rot = Quaternion.Euler(0, (float)rng.NextDouble() * 360f, 0);
                    Vector3 spot = p + Vector3.up * 0.6f;
                    F.RunExceptionSafe(() => { Vehicle.Create(model, spot, rot); });
                    placed++;
                }
            }
        }

        static bool IsFreeSpot(Vector3 p)
        {
            // libero se, guardando dall'alto, il primo oggetto colpito è il terreno e non c'è niente attorno
            if (!Physics.Raycast(p + Vector3.up * 60f, Vector3.down, out var hit, 80f)) return false;
            if (hit.collider.gameObject.name != "Terra") return false;
            return !Physics.CheckBox(new Vector3(p.x, 1.2f, p.z), new Vector3(1.6f, 1f, 3f), Quaternion.identity, ~0, QueryTriggerInteraction.Ignore);
        }
    }
}
