using Salento.Core;
using Salento.World;
using UnityEditor;

namespace Salento.EditorTools
{
    /// <summary>
    /// Menu Salento > Giro di misura: entra in Play, aspetta la mappa e fa fare a Misure il giro dei punti fissi.
    /// I numeri finiscono in Logs/misure_fps.txt (e in Console). Lo stato sta in SessionState perché il Play ricarica gli script.
    /// </summary>
    [InitializeOnLoad]
    public static class GiroMisura
    {
        const string Key = "Salento.GiroMisura";

        static GiroMisura()
        {
            if (SessionState.GetBool(Key, false)) EditorApplication.update += Tick;
        }

        [MenuItem("Salento/Giro di misura (circa 1 min)")]
        static void Avvia()
        {
            if (EditorApplication.isPlaying) { UnityEngine.Debug.LogWarning("[Misure] Ferma prima il Play."); return; }
            SessionState.SetBool(Key, true);
            EditorApplication.update -= Tick;
            EditorApplication.update += Tick;
            EditorApplication.isPlaying = true;
        }

        static void Tick()
        {
            if (!EditorApplication.isPlaying) return;
            var mondo = SalentoWorld.Instance;
            if (mondo == null || !mondo.IsBuilt || Ped.Instance == null || Misure.Instance == null) return;
            EditorApplication.update -= Tick;
            SessionState.SetBool(Key, false);
            Misure.Instance.Giro();
        }
    }
}
