using System.Linq;
using Salento.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Salento.EditorTools
{
    public static class SalentoEditorTools
    {
        internal const string SalentoScene = "Assets/Scenes/Salento.unity";

        /// <summary>
        /// Crea Assets/Scenes/Salento.unity (vuota: mondo, giocatore, telecamera e sole li crea SalentoBootstrap)
        /// e la mette come prima scena nelle Build Settings.
        /// </summary>
        [MenuItem("Salento/1. Crea scena Salento")]
        public static void CreateScene()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(SalentoScene) == null)
            {
                System.IO.Directory.CreateDirectory("Assets/Scenes");
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                EditorSceneManager.SaveScene(scene, SalentoScene);
            }
            EditorSceneManager.OpenScene(SalentoScene, OpenSceneMode.Single);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(SalentoScene, true) }
                .Concat(EditorBuildSettings.scenes.Where(s => s.path != SalentoScene)).ToArray();
            if (AssetDatabase.LoadAssetAtPath<Object>("Assets/Salento/Resources/Salento/Persone/Persona.controller") == null
                || AssetDatabase.LoadAssetAtPath<Object>("Assets/Salento/Resources/Salento/Personaggi/Personaggio.controller") == null)
                PersonaAnimator.Build();
            Debug.Log("[Salento] Scena pronta: premi Play.");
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
            foreach (var w in Object.FindObjectsByType<SalentoWorld>())
                if (w.gameObject.name == "Salento (anteprima)")
                    Object.DestroyImmediate(w.gameObject);
        }

        /// <summary>Crea la scena se manca, rifà il controller delle animazioni e costruisce Build/SalentoStories.exe.</summary>
        [MenuItem("Salento/4. Crea eseguibile Windows")]
        public static void BuildWindows()
        {
            PreparaPacchetto();
            var report = BuildPipeline.BuildPlayer(new[] { SalentoScene }, "Build/SalentoStories.exe",
                BuildTarget.StandaloneWindows64, BuildOptions.None);
            Debug.Log("[Salento] Build: " + report.summary.result + ", errori: " + report.summary.totalErrors);
        }

        /// <summary>Quello che serve prima di ogni pacchetto, Windows o Android: scena, animazioni, shader cercati per nome.</summary>
        internal static void PreparaPacchetto()
        {
            CreateScene();
            PersonaAnimator.Build();
            // shader che il codice cerca per nome (Shader.Find): senza questo nella build mancherebbero
            var gs = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset")[0]);
            var list = gs.FindProperty("m_AlwaysIncludedShaders");
            foreach (var name in new[] { "Standard", "Unlit/Color", "Unlit/Texture", "Sprites/Default" })
            {
                var sh = Shader.Find(name);
                bool has = false;
                for (int i = 0; i < list.arraySize; i++) has |= list.GetArrayElementAtIndex(i).objectReferenceValue == sh;
                if (sh == null || has) continue;
                list.InsertArrayElementAtIndex(list.arraySize);
                list.GetArrayElementAtIndex(list.arraySize - 1).objectReferenceValue = sh;
            }
            gs.ApplyModifiedPropertiesWithoutUndo();
        }

        [MenuItem("Salento/Azzera salvataggio")]
        public static void ResetSave()
        {
            Missions.SalentoSave.Reset();
            Debug.Log("[Salento] Salvataggio azzerato");
        }
    }
}
