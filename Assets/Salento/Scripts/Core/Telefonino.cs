using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Il cellulare in mano. Due modi: all'orecchio durante l'animazione "Telefono" (la clip porta la mano lì vicino ma vuota,
    /// così ogni fotogramma si gira il braccio e il telefono tocca mano e orecchio), e davanti al petto quando il giocatore
    /// ha lo schermo aperto (<see cref="Ped.ColTelefono"/>): non c'è una clip, il braccio destro si piega qui e la testa
    /// guarda in giù, sopra l'animazione che c'è (fermo o cammina). Si aggiunge da solo al primo Gesto("Telefono") o ColTelefono.
    /// </summary>
    public class Telefonino : MonoBehaviour
    {
        static readonly int s_stato = Animator.StringToHash("Telefono"), s_piedi = Animator.StringToHash("A piedi");
        static readonly string[] s_nomi = { "DEF-neck", "DEF-head", "DEF-upper_arm.R", "DEF-forearm.R", "DEF-hand.R" };
        const int Collo = 0, Testa = 1, Braccio = 2, Avambraccio = 3, Mano = 4;
        static Material s_mat, s_schermo;

        Ped m_ped;
        Animator m_anim;
        readonly Transform[] m_ossa = new Transform[5];
        readonly Quaternion[] m_letto = new Quaternion[5], m_scritto = new Quaternion[5];   // le ossa dell'animazione, e come le abbiamo lasciate noi
        Transform m_medio, m_indice, m_mignolo, m_tel;
        float m_cercaDa, m_inMano;      // 0 = l'animazione com'è, 1 = telefono davanti al petto

        void Awake() => m_ped = GetComponent<Ped>();

        void LateUpdate()
        {
            if (m_anim == null && !Ossa()) return;
            if (m_ossa[Mano] == null || m_ossa[Testa] == null) return;

            var st = m_anim.GetCurrentAnimatorStateInfo(0);
            var dopo = m_anim.GetNextAnimatorStateInfo(0);
            bool orecchio = (st.shortNameHash == s_stato && !m_anim.IsInTransition(0)) || dopo.shortNameHash == s_stato
                || (m_ped != null && m_ped.AlTelefono && !m_ped.IsRunOn && !m_ped.IsDead && st.shortNameHash == s_piedi && !m_anim.IsInTransition(0));   // ci parla camminando
            bool guarda = !orecchio && m_ped != null && m_ped.ColTelefono && !m_ped.IsDead && !m_ped.IsInCraft && !m_ped.ATerra && !m_ped.IsSwimming;
            if (m_inMano > 0f) Rimetti();
            else if (guarda) for (int i = 0; i < m_ossa.Length; i++) if (m_ossa[i] != null) m_letto[i] = m_ossa[i].localRotation;
            m_inMano = Mathf.MoveTowards(m_inMano, guarda ? 1f : 0f, Time.deltaTime * 4.5f);

            bool attivo = orecchio || m_inMano > 0.4f;
            if (m_tel == null)
            {
                if (!attivo && m_inMano <= 0f) return;
                m_tel = Crea();
            }
            if (m_tel.gameObject.activeSelf != attivo) m_tel.gameObject.SetActive(attivo);
            if (orecchio) AllOrecchio();
            if (m_inMano > 0f) DavantiAlPetto(orecchio);
        }

        void AllOrecchio()
        {
            // la clip tiene la mano aperta a 15 cm dall'orecchio: si gira il braccio verso l'orecchio
            // (così il palmo finisce da solo verso la testa e le dita avvolgono il telefono)
            Vector3 destra = transform.right, avanti = transform.forward;
            Vector3 orecchio = m_ossa[Testa].position + Vector3.up * 0.09f + destra * 0.08f;
            Vector3 centro = orecchio + destra * 0.02f + avanti * 0.035f - Vector3.up * 0.035f;
            var braccio = m_ossa[Braccio];
            if (braccio != null)
            {
                Vector3 bersaglio = centro + destra * 0.035f - Vector3.up * 0.04f;
                braccio.rotation = Quaternion.FromToRotation(m_ossa[Mano].position - braccio.position, bersaglio - braccio.position) * braccio.rotation;
            }
            // il telefono: schermo verso la guancia, lungo dall'orecchio verso la bocca
            m_tel.SetPositionAndRotation(centro, Quaternion.LookRotation(destra, (Vector3.up * 0.8f - avanti * 0.6f).normalized));
        }

        // Le misure sono provate in Blender su Uccio e Gino, fermi e mentre camminano.
        void DavantiAlPetto(bool orecchio)
        {
            Transform braccio = m_ossa[Braccio], avambraccio = m_ossa[Avambraccio], mano = m_ossa[Mano];
            if (braccio == null || avambraccio == null || m_medio == null || m_indice == null || m_mignolo == null) return;
            float k = Mathf.SmoothStep(0f, 1f, m_inMano);
            Vector3 destra = transform.right, avanti = transform.forward, su = Vector3.up;
            Quaternion braccio0 = braccio.localRotation, avambraccio0 = avambraccio.localRotation, mano0 = mano.localRotation;

            if (m_ossa[Collo] != null) m_ossa[Collo].rotation = Quaternion.AngleAxis(12f * k, destra) * m_ossa[Collo].rotation;
            m_ossa[Testa].rotation = Quaternion.AngleAxis(14f * k, destra) * m_ossa[Testa].rotation;

            // il polso va davanti allo sterno; il gomito resta basso e appena in fuori
            Vector3 spalla = braccio.position, meta = spalla + avanti * 0.33f - destra * 0.04f - su * 0.22f;
            float a = (avambraccio.position - spalla).magnitude, b = (mano.position - avambraccio.position).magnitude;
            Vector3 verso = meta - spalla;
            float d = Mathf.Min(verso.magnitude, (a + b) * 0.995f);
            verso.Normalize();
            float h = (a * a - b * b + d * d) / (2f * d);
            Vector3 polo = Vector3.ProjectOnPlane(destra * 0.35f - su - avanti * 0.3f, verso).normalized;
            Vector3 gomito = spalla + verso * h + polo * Mathf.Sqrt(Mathf.Max(0f, a * a - h * h));
            braccio.rotation = Quaternion.FromToRotation(avambraccio.position - spalla, gomito - spalla) * braccio.rotation;
            avambraccio.rotation = Quaternion.FromToRotation(mano.position - avambraccio.position, spalla + verso * d - avambraccio.position) * avambraccio.rotation;

            // il telefono guarda gli occhi; la mano lo tiene da dietro, con le dita di traverso
            Vector3 lungo = (su * 0.8f + avanti * 0.55f - destra * 0.05f).normalized;
            Vector3 faccia = Vector3.ProjectOnPlane(su * 0.45f - avanti * 0.85f - destra * 0.12f, lungo).normalized;
            Vector3 traverso = Vector3.ProjectOnPlane(Vector3.ProjectOnPlane(-destra, faccia), lungo).normalized;
            Vector3 dita = (lungo * 0.72f + traverso * 0.69f).normalized;
            Vector3 polso = mano.position, medio = (m_medio.position - polso).normalized;
            Vector3 palmo = Vector3.Cross(m_indice.position - polso, m_mignolo.position - polso).normalized;
            mano.rotation = Quaternion.LookRotation(dita, faccia) * Quaternion.Inverse(Quaternion.LookRotation(medio, palmo)) * mano.rotation;
            Quaternion aMano = Quaternion.Inverse(mano.rotation), giro = aMano * Quaternion.LookRotation(-faccia, lungo);
            Vector3 posto = aMano * (dita * 0.085f + faccia * 0.03f);

            // si alza e si abbassa piano; il telefono segue la mano (e se intanto va all'orecchio, passa da lì a qui)
            braccio.localRotation = Quaternion.Slerp(braccio0, braccio.localRotation, k);
            avambraccio.localRotation = Quaternion.Slerp(avambraccio0, avambraccio.localRotation, k);
            mano.localRotation = Quaternion.Slerp(mano0, mano.localRotation, k);
            for (int i = 0; i < m_ossa.Length; i++) if (m_ossa[i] != null) m_scritto[i] = m_ossa[i].localRotation;
            Vector3 dove = mano.position + mano.rotation * posto;
            Quaternion come = mano.rotation * giro;
            if (orecchio) { dove = Vector3.Lerp(m_tel.position, dove, k); come = Quaternion.Slerp(m_tel.rotation, come, k); }
            m_tel.SetPositionAndRotation(dove, come);
        }

        /// <summary>Se l'animazione non ha riscritto le ossa (gioco in pausa, personaggio fuori vista), si riparte da com'erano:
        /// se no la testa si abbasserebbe un po' di più a ogni fotogramma.</summary>
        void Rimetti()
        {
            for (int i = 0; i < m_ossa.Length; i++)
            {
                if (m_ossa[i] == null) continue;
                if (m_ossa[i].localRotation.Equals(m_scritto[i])) m_ossa[i].localRotation = m_letto[i];
                else m_letto[i] = m_ossa[i].localRotation;
            }
        }

        Transform Crea()
        {
            if (s_mat == null) s_mat = new Material(Shader.Find("Standard")) { color = new Color(0.05f, 0.05f, 0.06f) };
            if (s_schermo == null) s_schermo = new Material(Shader.Find("Unlit/Color") ?? Shader.Find("Standard")) { color = new Color(0.86f, 0.66f, 0.42f) };
            var tel = Pezzo(PrimitiveType.Cube, s_mat, transform);
            tel.name = "Telefonino";
            tel.localScale = new Vector3(0.068f, 0.145f, 0.011f);
            var schermo = Pezzo(PrimitiveType.Quad, s_schermo, tel);      // il lato che va alla guancia, o agli occhi
            schermo.localPosition = new Vector3(0f, 0f, -0.52f);
            schermo.localScale = new Vector3(0.9f, 0.94f, 1f);
            return tel;
        }

        static Transform Pezzo(PrimitiveType forma, Material mat, Transform padre)
        {
            var go = GameObject.CreatePrimitive(forma);
            Destroy(go.GetComponent<Collider>());
            go.GetComponent<Renderer>().sharedMaterial = mat;
            go.transform.SetParent(padre, false);
            return go.transform;
        }

        /// <summary>Trova animatore e ossa: la prima volta, e quando cambia il modello (vestiti).</summary>
        bool Ossa()
        {
            if (Time.time < m_cercaDa) return false;
            m_cercaDa = Time.time + 1f;
            m_anim = GetComponentInChildren<Animator>();
            if (m_anim == null) return false;
            m_inMano = 0f;
            foreach (var t in m_anim.GetComponentsInChildren<Transform>())
            {
                int i = System.Array.IndexOf(s_nomi, t.name);
                if (i >= 0) m_ossa[i] = t;
                else if (t.name == "DEF-f_middle.01.R") m_medio = t;
                else if (t.name == "DEF-f_index.01.R") m_indice = t;
                else if (t.name == "DEF-f_pinky.01.R") m_mignolo = t;
            }
            return true;
        }
    }
}
