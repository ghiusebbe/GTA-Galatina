using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Il cellulare in mano durante l'animazione "Telefono": la clip porta la mano vicino all'orecchio ma vuota,
    /// così ogni fotogramma il telefono si mette tra la mano destra e l'orecchio (tocca tutti e due).
    /// Si aggiunge da solo al primo Gesto("Telefono").
    /// </summary>
    public class Telefonino : MonoBehaviour
    {
        static readonly int s_stato = Animator.StringToHash("Telefono");
        static Material s_mat;

        Animator m_anim;
        Transform m_mano, m_testa, m_tel, m_braccio;

        void LateUpdate()
        {
            if (m_anim == null) m_anim = GetComponentInChildren<Animator>();
            if (m_mano == null) m_mano = Trova("DEF-hand.R");
            if (m_testa == null) m_testa = Trova("DEF-head");
            if (m_anim == null || m_mano == null || m_testa == null) return;

            var st = m_anim.GetCurrentAnimatorStateInfo(0);
            var dopo = m_anim.GetNextAnimatorStateInfo(0);
            bool attivo = (st.shortNameHash == s_stato && !m_anim.IsInTransition(0)) || dopo.shortNameHash == s_stato;
            if (m_tel == null)
            {
                if (!attivo) return;
                m_tel = Crea();
            }
            m_tel.gameObject.SetActive(attivo);
            if (!attivo) return;

            // la clip tiene la mano aperta a 15 cm dall'orecchio: si gira il braccio verso l'orecchio
            // (così il palmo finisce da solo verso la testa e le dita avvolgono il telefono)
            if (m_braccio == null) m_braccio = Trova("DEF-upper_arm.R");
            Vector3 destra = transform.right, avanti = transform.forward;
            Vector3 orecchio = m_testa.position + Vector3.up * 0.09f + destra * 0.08f;
            Vector3 centro = orecchio + destra * 0.02f + avanti * 0.035f - Vector3.up * 0.035f;
            if (m_braccio != null)
            {
                Vector3 bersaglio = centro + destra * 0.035f - Vector3.up * 0.04f;
                m_braccio.rotation = Quaternion.FromToRotation(m_mano.position - m_braccio.position, bersaglio - m_braccio.position) * m_braccio.rotation;
            }
            // il telefono: schermo verso la guancia, lungo dall'orecchio verso la bocca
            m_tel.SetPositionAndRotation(centro, Quaternion.LookRotation(destra, (Vector3.up * 0.8f - avanti * 0.6f).normalized));
            m_tel.localScale = new Vector3(0.068f, 0.145f, 0.011f);
        }

        Transform Crea()
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = "Telefonino";
            Destroy(go.GetComponent<Collider>());
            if (s_mat == null) s_mat = new Material(Shader.Find("Standard")) { color = new Color(0.05f, 0.05f, 0.06f) };
            go.GetComponent<Renderer>().sharedMaterial = s_mat;
            go.transform.SetParent(transform, true);
            return go.transform;
        }

        Transform Trova(string nome)
        {
            foreach (var t in GetComponentsInChildren<Transform>()) if (t.name == nome) return t;
            return null;
        }
    }
}
