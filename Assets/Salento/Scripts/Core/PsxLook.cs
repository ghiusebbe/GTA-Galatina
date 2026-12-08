using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Stile PS2 sulla camera: il mondo si disegna a 480 righe e poi si ingrandisce un po' morbido,
    /// con colori leggermente ridotti e un dithering appena visibile. L'HUD (OnGUI) resta nitido perché arriva dopo.
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public class PsxLook : MonoBehaviour
    {
        [Tooltip("Righe dell'immagine: la PS2 usava 448-480")]
        public int height = 480;
        [Tooltip("Livelli per canale: 63 = framebuffer a 16 bit con dithering leggero")]
        public float levels = 63f;

        Material m_mat;

        void OnRenderImage(RenderTexture src, RenderTexture dst)
        {
            if (m_mat == null)
            {
                var sh = Resources.Load<Shader>("Salento/PsxPost");
                if (sh == null) { Graphics.Blit(src, dst); return; }
                m_mat = new Material(sh) { hideFlags = HideFlags.HideAndDontSave };
            }
            int h = Mathf.Min(height, src.height);
            int w = Mathf.RoundToInt(h * (float)src.width / src.height);
            var low = RenderTexture.GetTemporary(w, h, 0, src.format);
            low.filterMode = FilterMode.Bilinear;   // morbido come sul televisore, non a pixel netti
            m_mat.SetVector("_LowRes", new Vector4(w, h, 0f, 0f));
            m_mat.SetFloat("_Levels", levels);
            Graphics.Blit(src, low, m_mat);
            Graphics.Blit(low, dst);
            RenderTexture.ReleaseTemporary(low);
        }

        void OnDestroy() { if (m_mat != null) Destroy(m_mat); }
    }
}
