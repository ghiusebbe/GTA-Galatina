using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Stile PS2 leggero sulla camera: il mondo si disegna a 720 righe con i bordi lisciati (su Full HD sono meno della metà
    /// dei pixel da colorare), poi colori appena ridotti e l'ingrandimento morbido sullo schermo.
    /// Era a 480 righe senza lisciatura: l'utente l'ha voluto più leggero (22/12/2026).
    /// L'HUD (OnGUI) resta nitido perché arriva dopo.
    /// </summary>
    [RequireComponent(typeof(Camera))]
    public class PsxLook : MonoBehaviour
    {
        [Tooltip("Righe dell'immagine: più basso = effetto PS2 più forte (la PS2 vera usava 448-480). Chi gioca le cambia dalle opzioni")]
        public int height = 720;
        [Tooltip("Lisciatura dei bordi (1, 2, 4 o 8 campioni): senza, fili della luce e ringhiere si spezzano")]
        public int bordi = 4;
        [Tooltip("Livelli per canale: 63 = framebuffer a 16 bit della PS2, 127 = si nota appena")]
        public float levels = 127f;

        Material m_mat;
        Camera m_cam;
        RenderTexture m_low;

        public int Righe => Mathf.Min(Mathf.RoundToInt(height * Opzioni.Nitidezza), Screen.height);

        void Awake() => m_cam = GetComponent<Camera>();

        // prima che la camera disegni: le si dà l'immagine piccola
        void OnPreCull()
        {
            int h = Righe;
            int w = Mathf.RoundToInt(h * (float)Screen.width / Screen.height);
            m_low = RenderTexture.GetTemporary(w, h, 24, m_cam.allowHDR ? RenderTextureFormat.DefaultHDR : RenderTextureFormat.Default,
                RenderTextureReadWrite.Default, bordi);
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
                m_mat.SetFloat("_Sbornia", Sbornia.Vista);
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
