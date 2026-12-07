using System.Linq;
using Salento.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Salento.EditorTools
{
    public static class SalentoEditorTools
    {
        const string DemoScene = "Assets/Scenes/Demo.unity";
        const string SalentoScene = "Assets/Scenes/Salento.unity";
        const string UiPrefab = "Assets/Prefabs/UI.prefab";
        const string WorldPrefab = "Assets/Prefabs/World.prefab";

        /// <summary>
        /// Crea Assets/Scenes/Salento.unity partendo dalla scena Demo (che non carica il mondo di San Andreas),
        /// rimuove i cubi di prova, la aggiunge alle Build Settings e al menu "Start Game".
        /// </summary>
        [MenuItem("Salento/1. Crea scena Salento")]
        public static void CreateScene()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;

            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(SalentoScene) == null)
            {
                if (!AssetDatabase.CopyAsset(DemoScene, SalentoScene))
                {
                    EditorUtility.DisplayDialog("Salento", "Impossibile copiare " + DemoScene, "OK");
                    return;
                }
            }

            var scene = EditorSceneManager.OpenScene(SalentoScene, OpenSceneMode.Single);
            foreach (var root in scene.GetRootGameObjects())
            {
                string n = root.name;
                if (n == "Ground" || n == "Obstacles" || n.StartsWith("Cube"))
                    Object.DestroyImmediate(root);
            }
            UnityEditor.AI.NavMeshBuilder.ClearAllNavMeshes();

            // Ciclo giorno/notte: prendiamo il prefab World (sole + DayTimeManager) togliendo il mondo di San Andreas.
            // Serve perché le missioni notturne usano "setHour".
            if (Object.FindObjectOfType<SanAndreasUnity.Behaviours.World.DayTimeManager>() == null)
            {
                var worldPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(WorldPrefab);
                if (worldPrefab != null)
                {
                    var inst = (GameObject)PrefabUtility.InstantiatePrefab(worldPrefab, scene);
                    PrefabUtility.UnpackPrefabInstance(inst, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction);
                    inst.name = "Giorno e notte";
                    foreach (var childName in new[] { "Cell", "Water", "Player Spawns", "Preview Camera", "Focus" })
                    {
                        var child = inst.transform.Find(childName);
                        if (child != null) Object.DestroyImmediate(child.gameObject);
                    }
                    // il sole lo porta il prefab: togliamo quello della scena Demo
                    foreach (var root in scene.GetRootGameObjects())
                        if (root.name == "Directional Light")
                            Object.DestroyImmediate(root);
                }
            }

            if (Object.FindObjectOfType<SalentoWorld>() == null)
            {
                var go = new GameObject("Salento Systems");
                go.AddComponent<SalentoWorld>();
                go.AddComponent<SalentoNavMesh>();
                go.AddComponent<Missions.MissionManager>();
                go.AddComponent<Missions.MissionHUD>();
                go.AddComponent<ParkedVehicles>();
                go.AddComponent<TrafficManager>();
                go.AddComponent<PedestrianManager>();
                go.AddComponent<Missions.SalentoMinimap>();
            }

            EditorSceneManager.MarkSceneDirty(scene);
            EditorSceneManager.SaveScene(scene);

            // Build Settings
            var scenes = EditorBuildSettings.scenes.ToList();
            if (!scenes.Any(s => s.path == SalentoScene))
            {
                scenes.Add(new EditorBuildSettingsScene(SalentoScene, true));
                EditorBuildSettings.scenes = scenes.ToArray();
            }

            AddToStartGameWindow();

            EditorUtility.DisplayDialog("Salento",
                "Scena Salento creata.\n\nApri Assets/Scenes/Startup.unity, premi Play, poi Start Game → \"Salento\".", "Mena!");
        }

        static void AddToStartGameWindow()
        {
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(UiPrefab);
            if (prefab == null) return;
            var win = prefab.GetComponentInChildren<SanAndreasUnity.UI.StartGameWindow>(true);
            if (win == null) return;
            var so = new SerializedObject(win);
            var prop = so.FindProperty("m_availableScenes");
            for (int i = 0; i < prop.arraySize; i++)
                if (prop.GetArrayElementAtIndex(i).stringValue == SalentoBootstrap.SceneName) return;
            prop.InsertArrayElementAtIndex(0);
            prop.GetArrayElementAtIndex(0).stringValue = SalentoBootstrap.SceneName;
            so.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SavePrefabAsset(prefab);
        }

        /// <summary>Genera la mappa nella scena aperta, senza premere Play (utile per guardarla dall'alto).</summary>
        [MenuItem("Salento/2. Anteprima mappa nell'editor")]
        public static void Preview()
        {
            ClearPreview();
            var go = new GameObject("Salento (anteprima)");
            go.hideFlags = HideFlags.DontSave;
            var w = go.AddComponent<SalentoWorld>();
            w.buildOnAwake = false;
            w.Build();
            Selection.activeGameObject = go;
            SceneView.lastActiveSceneView?.FrameSelected();
        }

        [MenuItem("Salento/3. Rimuovi anteprima")]
        public static void ClearPreview()
        {
            foreach (var w in Object.FindObjectsOfType<SalentoWorld>())
                if (w.gameObject.name == "Salento (anteprima)")
                    Object.DestroyImmediate(w.gameObject);
        }

        [MenuItem("Salento/Azzera salvataggio")]
        public static void ResetSave()
        {
            Missions.SalentoSave.Reset();
            Debug.Log("[Salento] Salvataggio azzerato");
        }
    }
}
