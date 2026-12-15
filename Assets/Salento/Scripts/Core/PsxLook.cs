using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Stile PS2 sulla camera: il mondo si disegna direttamente a 480 righe (su Full HD sono circa 5 volte meno pixel
    /// da colorare), poi colori leggermente ridotti, un dithering appena visibile e l'ingrandimento morbido sullo schermo.
    /// L'HUD (OnGUI) resta nitido perché arriva dopo.
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public class PsxLook : MonoBehaviour
    {
        [Tooltip("Righe dell'immagine: la PS2 usava 448-480")]
        public int height = 480;
        [Tooltip("Livelli per canale: 63 = framebuffer a 16 bit con dithering leggero")]
        public float levels = 63f;

        Material m_mat;
        Camera m_cam;
        RenderTexture m_low;

        void Awake() => m_cam = GetComponent<Camera>();

        // prima che la camera disegni: le si dà l'immagine piccola
        void OnPreCull()
        {
            int h = Mathf.Min(height, Screen.height);
            int w = Mathf.RoundToInt(h * (float)Screen.width / Screen.height);
            m_low = RenderTexture.GetTemporary(w, h, 24, m_cam.allowHDR ? RenderTextureFormat.DefaultHDR : RenderTextureFormat.Default);
            m_low.filterMode = FilterMode.Bilinear;
            m_cam.targetTexture = m_low;
        }

        // dopo: colori e dithering sull'immagine piccola, poi ingrandita sullo schermo (morbida come sul televisore)
        void OnPostRender()
        {
            m_cam.targetTexture = null;
            if (m_low == null) return;
            if (m_mat == null)
            {
                var sh = Resources.Load<Shader>("Salento/PsxPost");
                if (sh != null) m_mat = new Material(sh) { hideFlags = HideFlags.HideAndDontSave };
            }
            var finita = RenderTexture.GetTemporary(m_low.width, m_low.height, 0);
            finita.filterMode = FilterMode.Bilinear;
            if (m_mat != null)
            {
                m_mat.SetVector("_LowRes", new Vector4(m_low.width, m_low.height, 0f, 0f));
                m_mat.SetFloat("_Levels", levels);
                Graphics.Blit(m_low, finita, m_mat);
            }
            else Graphics.Blit(m_low, finita);
            Graphics.Blit(finita, (RenderTexture)null);
            RenderTexture.ReleaseTemporary(finita);
            RenderTexture.ReleaseTemporary(m_low);
            m_low = null;
        }

        void OnDisable()
        {
            if (m_cam != null) m_cam.targetTexture = null;
            if (m_low != null) { RenderTexture.ReleaseTemporary(m_low); m_low = null; }
        }

        void OnDestroy() { if (m_mat != null) Destroy(m_mat); }
    }
}
