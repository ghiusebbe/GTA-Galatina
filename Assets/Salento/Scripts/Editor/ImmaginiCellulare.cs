using UnityEditor;
using UnityEngine;

namespace Salento.EditorTools
{
    /// <summary>
    /// Immagini più piccole solo su telefono (Android e iPhone): sul PC non cambia niente, e i PNG restano come sono.
    /// Su uno schermo da sei pollici, col mondo disegnato a 480 righe (Core/Cellulare.cs), la differenza non si vede; in
    /// memoria e nel pacchetto un'immagine dimezzata pesa un quarto.
    /// Gira dopo LandmarkImport e PersonaAnimator e parte dal limite che hanno deciso loro: può solo abbassarlo.
    /// Le cartelle che qui non compaiono (personaggi, insegne, HUD, modelli) restano come sul PC: sono già piccole o si leggono.
    /// </summary>
    public class ImmaginiCellulare : AssetPostprocessor
    {
        const string R = "Assets/Salento/Resources/Salento/";
        static readonly string[] Telefoni = { "Android", "iPhone" };

        public override int GetPostprocessOrder() => 100;

        void OnPreprocessTexture()
        {
            int lato = Lato(assetPath);
            if (lato <= 0) return;
            var tx = (TextureImporter)assetImporter;
            lato = Mathf.Min(lato, tx.maxTextureSize);
            foreach (var nome in Telefoni)
            {
                var ps = tx.GetPlatformTextureSettings(nome);
                ps.name = nome;
                ps.overridden = true;
                ps.maxTextureSize = lato;
                ps.format = TextureImporterFormat.Automatic;
                ps.textureCompression = tx.textureCompression;
                tx.SetPlatformTextureSettings(ps);
            }
        }

        /// <summary>Lato massimo sul telefono; 0 = come sul PC.</summary>
        static int Lato(string path)
        {
            // le carte dei paesi per la minimappa: 2048 sul PC; nel riquadro della minimappa di un telefono ne bastano la metà
            if (path.StartsWith(R + "Minimappa/")) return 1024;
            // muri, tetti, strade, facciate: 512 (le facciate alte 1024 diventano 256 x 512, come su PS2)
            if (path.StartsWith(R + "Textures/")) return 512;
            return 0;
        }
    }
}
