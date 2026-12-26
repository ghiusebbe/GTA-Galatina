using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Chi chiama il taxi: il braccio destro in alto che si agita, sopra l'animazione che c'è (le clip un gesto così non ce l'hanno).
    /// Si accende e si spegne con <see cref="Su"/>, e il braccio sale e scende piano.
    /// </summary>
    public class ManoAlzata : MonoBehaviour
    {
        static readonly string[] s_nomi = { "DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R" };
        const int Braccio = 0, Avambraccio = 1, Mano = 2;

        public bool Su;
        readonly Transform[] m_ossa = new Transform[3];
        readonly Quaternion[] m_letto = new Quaternion[3], m_scritto = new Quaternion[3];     // le ossa dell'animazione, e come le abbiamo lasciate noi
        Transform m_medio, m_indice, m_mignolo;
        readonly System.Collections.Generic.List<Transform> m_dita = new System.Collections.Generic.List<Transform>();
        readonly System.Collections.Generic.List<Quaternion> m_tese = new System.Collections.Generic.List<Quaternion>(), m_ditaLetto = new System.Collections.Generic.List<Quaternion>(),
            m_ditaScritto = new System.Collections.Generic.List<Quaternion>();
        Ped m_ped;
        float m_quanto, m_fase;

        void Awake()
        {
            m_ped = GetComponent<Ped>();
            m_fase = transform.position.x;
            foreach (var t in GetComponentsInChildren<Transform>())
            {
                if (t.name.StartsWith("DEF-f_") && t.name.EndsWith(".R"))
                {
                    m_dita.Add(t);
                    m_tese.Add(t.localRotation);            // appena creato è ancora nella posa del modello, con la mano aperta
                    m_ditaLetto.Add(t.localRotation);
                    m_ditaScritto.Add(t.localRotation);
                }
                int i = System.Array.IndexOf(s_nomi, t.name);
                if (i >= 0) m_ossa[i] = t;
                else if (t.name == "DEF-f_middle.01.R") m_medio = t;
                else if (t.name == "DEF-f_index.01.R") m_indice = t;
                else if (t.name == "DEF-f_pinky.01.R") m_mignolo = t;
            }
            if (m_ossa[Braccio] == null || m_ossa[Avambraccio] == null || m_ossa[Mano] == null || m_medio == null || m_indice == null || m_mignolo == null) enabled = false;
        }

        void LateUpdate()
        {
            bool su = Su && m_ped != null && !m_ped.IsDead && !m_ped.ATerra;
            if (m_quanto <= 0f && !su) return;
            // se l'animazione non ha riscritto le ossa (gioco in pausa, fuori vista) si riparte da com'erano
            for (int i = 0; i < 3; i++)
            {
                if (m_quanto > 0f && m_ossa[i].localRotation.Equals(m_scritto[i])) m_ossa[i].localRotation = m_letto[i];
                else m_letto[i] = m_ossa[i].localRotation;
            }
            for (int i = 0; i < m_dita.Count; i++)
            {
                if (m_quanto > 0f && m_dita[i].localRotation.Equals(m_ditaScritto[i])) m_dita[i].localRotation = m_ditaLetto[i];
                else m_ditaLetto[i] = m_dita[i].localRotation;
            }
            m_quanto = Mathf.MoveTowards(m_quanto, su ? 1f : 0f, Time.deltaTime * 3f);
            float k = Mathf.SmoothStep(0f, 1f, m_quanto);
            Alza(k, Mathf.Sin(Time.time * 7f + m_fase));
            for (int i = 0; i < m_dita.Count; i++)
                m_ditaScritto[i] = m_dita[i].localRotation = Quaternion.Slerp(m_ditaLetto[i], m_tese[i], 0.8f * k);
            for (int i = 0; i < 3; i++) m_scritto[i] = m_ossa[i].localRotation;
        }

        // Misure provate in Blender su un uomo e una donna della folla.
        void Alza(float k, float onda)
        {
            Transform braccio = m_ossa[Braccio], avambraccio = m_ossa[Avambraccio], mano = m_ossa[Mano];
            Vector3 destra = transform.right, avanti = transform.forward, su = Vector3.up;
            Quaternion braccio0 = braccio.localRotation, avambraccio0 = avambraccio.localRotation, mano0 = mano.localRotation;

            // il polso sopra la testa, un po' in fuori e avanti; il gomito resta di lato
            Vector3 spalla = braccio.position, verso = su * 0.46f + destra * (0.16f + 0.07f * onda) + avanti * 0.12f;
            float a = (avambraccio.position - spalla).magnitude, b = (mano.position - avambraccio.position).magnitude;
            float d = Mathf.Min(verso.magnitude, (a + b) * 0.96f);
            verso.Normalize();
            float h = (a * a - b * b + d * d) / (2f * d);
            Vector3 polo = Vector3.ProjectOnPlane(destra + avanti * 0.25f, verso).normalized;
            Vector3 gomito = spalla + verso * h + polo * Mathf.Sqrt(Mathf.Max(0f, a * a - h * h));
            braccio.rotation = Quaternion.FromToRotation(avambraccio.position - spalla, gomito - spalla) * braccio.rotation;
            avambraccio.rotation = Quaternion.FromToRotation(mano.position - avambraccio.position, spalla + verso * d - avambraccio.position) * avambraccio.rotation;

            // la mano aperta verso la strada, che dondola col braccio
            Vector3 dita = (su + destra * (0.12f + 0.28f * onda) + avanti * 0.12f).normalized;
            Vector3 faccia = Vector3.ProjectOnPlane(avanti, dita).normalized;
            Vector3 polso = mano.position, medio = (m_medio.position - polso).normalized;
            Vector3 palmo = Vector3.Cross(m_mignolo.position - polso, m_indice.position - polso).normalized;
            mano.rotation = Quaternion.LookRotation(dita, faccia) * Quaternion.Inverse(Quaternion.LookRotation(medio, palmo)) * mano.rotation;

            braccio.localRotation = Quaternion.Slerp(braccio0, braccio.localRotation, k);
            avambraccio.localRotation = Quaternion.Slerp(avambraccio0, avambraccio.localRotation, k);
            mano.localRotation = Quaternion.Slerp(mano0, mano.localRotation, k);
        }
    }
}
