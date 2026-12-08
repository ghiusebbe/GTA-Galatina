using UnityEditor;

namespace Salento.EditorTools
{
    /// <summary>
    /// I monumenti entrano nella NavMesh costruita durante il gioco (SalentoNavMesh): senza Read/Write
    /// funziona solo nell'editor, nel gioco compilato i pedoni ci passerebbero attraverso.
    /// </summary>
    public class LandmarkImport : AssetPostprocessor
    {
        void OnPreprocessModel()
        {
            if (!assetPath.StartsWith("Assets/Salento/Modelli/") && !assetPath.StartsWith("Assets/Salento/Resources/Salento/Landmarks/"))
                return;
            ((ModelImporter)assetImporter).isReadable = true;
        }
    }
}
