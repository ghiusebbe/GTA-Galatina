using System.IO;
using UnityEditor;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Le immagini chiuse dentro gli FBX dei veicoli (Modelli/veicoli_esterni.py) Unity non le usa finché non vengono
    /// estratte: senza, in gioco spariscono livree, fari e cerchi. Da rilanciare quando si rifà uno di quei modelli.
    /// </summary>
    public static class TextureVeicoli
    {
        const string Veicoli = "Assets/Salento/Resources/Salento/Veicoli", Uscita = "Assets/Salento/Modelli/TextureVeicoli";

        [MenuItem("Salento/Veicoli: estrai le texture dai modelli")]
        public static void Estrai()
        {
            foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { Veicoli }))
            {
                string fbx = AssetDatabase.GUIDToAssetPath(guid), cartella = Uscita + "/" + Path.GetFileNameWithoutExtension(fbx);
                var imp = (ModelImporter)AssetImporter.GetAtPath(fbx);
                if (!imp.ExtractTextures(cartella)) continue;   // niente immagini dentro
                AssetDatabase.Refresh();
                int n = 0;
                foreach (var t in AssetDatabase.FindAssets("t:Texture2D", new[] { cartella }))
                {
                    var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(AssetDatabase.GUIDToAssetPath(t));
                    imp.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Texture2D), tex.name), tex);
                    n++;
                }
                if (n > 0) imp.SaveAndReimport();
                Debug.Log($"[Salento] {Path.GetFileName(fbx)}: {n} texture ricollegate");
            }
        }
    }
}
