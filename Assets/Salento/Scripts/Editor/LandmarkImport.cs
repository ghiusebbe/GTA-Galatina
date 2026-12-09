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

        /// <summary>Foglie degli alberi a carte: senza questo, con le mipmap le chiome si svuotano da lontano.</summary>
        void OnPreprocessTexture()
        {
            var nome = System.IO.Path.GetFileName(assetPath);
            if (!assetPath.StartsWith("Assets/Salento/Resources/Salento/Textures/props/") ||
                !(nome.StartsWith("chioma_") || nome.StartsWith("fronda_"))) return;
            var ti = (TextureImporter)assetImporter;
            ti.alphaIsTransparency = true;
            ti.mipMapsPreserveCoverage = true;
            ti.alphaTestReferenceValue = 0.5f;
        }
    }
}
