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
            const string R = "Assets/Salento/Resources/Salento/";
            var tx = (TextureImporter)assetImporter;
            // RAM: le mappe dei paesi (2000 px, non potenza di due) restavano non compresse, 40 MB l'una;
            // insegne e cartelloni si guardano da lontano e in stile PS2 non servono più grandi di così
            if (assetPath.StartsWith(R + "Minimappa/paese_")) { tx.npotScale = TextureImporterNPOTScale.ToNearest; tx.textureCompression = TextureImporterCompression.Compressed; }
            if (assetPath.StartsWith(R + "Insegne/") || assetPath.StartsWith(R + "Cartelli/")) tx.maxTextureSize = 512;
            if (assetPath.StartsWith(R + "Pubblicita/")) tx.maxTextureSize = 1024;
            // il gioco prende le proporzioni dell'insegna dalla texture: portata a potenza di due (320 righe → 256) usciva schiacciata
            if (assetPath.StartsWith(R + "Insegne/")) tx.npotScale = TextureImporterNPOTScale.None;
            // il colore dei bordi continua sotto il trasparente: senza, da lontano insegne e stemmi hanno un alone nero
            if (assetPath.StartsWith(R + "Insegne/") || assetPath.StartsWith(R + "Marche/")) tx.alphaIsTransparency = true;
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
