using Salento.World;
using UnityEditor;

namespace Salento.EditorTools
{
    /// <summary>
    /// La Gym dall'editor: il menu la fa partire, e quando in gioco si sceglie di passare dalla Gym al Salento (o viceversa) qui si rimette Play
    /// dalla parte giusta. La scelta vale per una volta: il Play normale parte sempre nel Salento.
    /// </summary>
    static class GymEditor
    {
        [MenuItem("Salento/Gym: prova le stanze")]
        static void Prova()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) { UnityEngine.Debug.Log("[Gym] Prima ferma il gioco."); return; }
            SalentoEditorTools.CreateScene();
            if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != SalentoBootstrap.SceneName) return;      // ha annullato il salvataggio della scena aperta
            SessionState.SetBool(Gym.ChiaveEditor, true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Ascolta()
        {
            EditorApplication.playModeStateChanged -= Cambia;
            EditorApplication.playModeStateChanged += Cambia;
        }

        static void Cambia(PlayModeStateChange stato)
        {
            if (stato != PlayModeStateChange.EnteredEditMode) return;
            int riparti = SessionState.GetInt(Gym.ChiaveRiparti, 0);      // 1 = Gym, 2 = Salento
            SessionState.EraseInt(Gym.ChiaveRiparti);
            SessionState.SetBool(Gym.ChiaveEditor, riparti == 1);
            if (riparti > 0) EditorApplication.delayCall += EditorApplication.EnterPlaymode;
        }
    }
}
