using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Una persona vera sulla spiaggia, quando il giocatore è vicino (la crea e la toglie Bagnanti). Chi sta steso o seduto tiene
    /// la posa di pose_mare.json osso per osso, respira e gira la testa; chi sta in piedi, passeggia o nuota usa le animazioni di
    /// tutti. Se sente sparare, lo toccano o gli arriva addosso un'auto si alza e diventa un passante qualsiasi che scappa.
    /// </summary>
    public class Bagnante : MonoBehaviour
    {
        const float Alzata = 0.6f;          // secondi per passare dalla posa alle animazioni

        GenteMare.Posto m_posto;
        Ped m_ped;
        SalentoWalker m_passante;
        CharacterController m_cc;
        CapsuleCollider m_steso;
        Animator m_anim;
        Transform[] m_ossa, m_ferme;
        Quaternion[] m_rot;
        Vector3[] m_pos;
        int m_petto = -1, m_collo = -1, m_testa = -1;
        float m_peso, m_vita, m_auto, m_fase, m_turno;
        bool m_inPiedi, m_mosso, m_paura;

        /// <summary>null se il modello non c'è: allora resta la figura leggera.</summary>
        public static Bagnante Crea(GenteMare.Posto o)
        {
            int modello = GenteMare.Modello(o.corpo, o.costume);
            var chi = CharacterCatalog.GetCharacter(modello);
            if (chi == null || CharacterCatalog.LoadPrefab(chi.risorsa) == null) return null;
            Vector3 p = o.SiMuove ? o.Lungo(o.s, out var verso) : o.p;
            Quaternion giro = o.giro;
            if (o.via != null) { o.Lungo(o.s, out verso); giro = Quaternion.LookRotation(verso * o.senso); }
            var ped = Ped.Spawn(modello, p + Vector3.up * (o.InPosa || o.InAcqua || o.fisso ? 0f : 0.05f), giro, modello);
            var b = ped.gameObject.AddComponent<Bagnante>();
            b.Init(o, ped);
            return b;
        }

        void Init(GenteMare.Posto o, Ped ped)
        {
            m_posto = o; m_ped = ped;
            m_cc = GetComponent<CharacterController>();
            m_anim = ped.Animatore;
            m_vita = ped.Health;
            m_fase = GenteMare.Modello(o.corpo, o.costume) * 1.7f + o.p.x;
            m_passante = gameObject.AddComponent<SalentoWalker>();
            m_passante.Init(ped, Mathf.RoundToInt(o.p.x * 31f + o.p.z * 17f));
            m_passante.enabled = false;
            if (o.fisso) m_cc.enabled = false;       // sta dentro l'ingombro del chiosco
            if (!o.InPosa) return;

            var posa = GenteMare.PosaDi(o, out var ossa, out var ferme);
            if (posa == null) return;
            var dove = new Dictionary<string, Transform>();
            foreach (var t in GetComponentsInChildren<Transform>()) dove[t.name] = t;
            m_ossa = new Transform[ossa.Count];
            m_rot = new Quaternion[ossa.Count];
            for (int i = 0; i < ossa.Count; i++)
            {
                dove.TryGetValue(ossa[i], out m_ossa[i]);
                m_rot[i] = new Quaternion(posa.rot[i * 4], posa.rot[i * 4 + 1], posa.rot[i * 4 + 2], posa.rot[i * 4 + 3]).normalized;
                if (ossa[i] == "DEF-spine.003") m_petto = i;
                else if (ossa[i] == "DEF-neck") m_collo = i;
                else if (ossa[i] == "DEF-head") m_testa = i;
            }
            m_ferme = new Transform[ferme.Count];
            m_pos = new Vector3[ferme.Count];
            for (int i = 0; i < ferme.Count; i++)
            {
                dove.TryGetValue(ferme[i], out m_ferme[i]);
                m_pos[i] = new Vector3(posa.pos[i * 3], posa.pos[i * 3 + 1], posa.pos[i * 3 + 2]);
            }
            m_peso = 1f;
            if (m_anim != null) m_anim.enabled = false;
            m_cc.enabled = false;
            Corpo(o.posa);
        }

        /// <summary>L'ingombro di chi non sta in piedi: ci si inciampa e lo si può colpire.</summary>
        void Corpo(GenteMare.Posa posa)
        {
            m_steso = gameObject.AddComponent<CapsuleCollider>();
            bool steso = posa == GenteMare.Posa.Supino || posa == GenteMare.Posa.Prono || posa == GenteMare.Posa.Lettino;
            float seduta = posa == GenteMare.Posa.Sgabello ? 0.85f : posa == GenteMare.Posa.Seduto ? 0.1f : 0.35f;
            m_steso.radius = steso ? 0.2f : 0.25f;
            m_steso.height = steso ? 1.7f : 0.95f;
            m_steso.direction = steso ? 2 : 1;
            m_steso.center = steso ? new Vector3(0f, posa == GenteMare.Posa.Lettino ? 0.45f : 0.2f, 0f) : new Vector3(0f, seduta + 0.45f, -0.15f);
            m_ped.Petto = m_steso.center.y;
        }

        void Start()
        {
            m_ped.IsTalking = m_posto.posa == GenteMare.Posa.Parla && Random.value < 0.5f;
            if (m_posto.posa == GenteMare.Posa.Braccia) m_ped.Gesto("Braccia");
        }

        void Update()
        {
            if (m_inPiedi) return;
            if (m_ped.IsDead) { Muore(); return; }
            if (Time.time >= m_auto)
            {
                m_auto = Time.time + 0.3f;
                if (AutoAddosso(out Vector3 da)) m_passante.PanicFrom(da, 5f);
            }
            bool paura = m_passante.InFuga || m_ped.Health < m_vita - 0.5f;
            if (paura && !m_posto.fisso) { Alzati(); return; }
            if (paura && !m_paura) m_ped.Gesto("Sorpreso");      // dietro al banco non si scappa
            m_paura = paura;
            if (m_posto.via != null) Cammina();
            if (m_posto.posa == GenteMare.Posa.Parla && !paura && Time.time >= m_turno) Chiacchiera();
        }

        /// <summary>Un po' parla e un po' ascolta. Ognuno per conto suo: chi sta in cerchio in spiaggia è fatto a uno a uno.</summary>
        void Chiacchiera()
        {
            m_ped.IsTalking = !m_ped.IsTalking;
            m_turno = Time.time + Random.Range(3f, 7f);
            m_ped.Gesto((m_ped.IsTalking ? Gesti.Scegli("parla", "", m_ped.Donna) : Gesti.ComeAscolta(m_ped)) ?? "A piedi", 0f, 0.35f);
        }

        /// <summary>Segue un punto che gli sta un metro e mezzo davanti lungo la via.</summary>
        void Cammina()
        {
            Vector3 qui = transform.position, la = m_posto.Lungo(m_posto.s, out _);
            Vector3 d = la - qui;
            d.y = 0f;
            if (d.magnitude < 1.5f) m_posto.Avanza(m_ped.walkSpeed * Time.deltaTime * 1.6f);
            m_ped.IsWalkOn = true;
            m_ped.Movement = d.sqrMagnitude < 0.04f ? Vector3.zero : d.normalized * (m_posto.InAcqua ? 0.45f : 1f);
        }

        bool AutoAddosso(out Vector3 da)
        {
            da = default;
            for (int i = 0; i < Car.All.Count; i++)
            {
                var a = Car.All[i];
                if (a == null || a.IsWrecked || Mathf.Abs(a.Speed) < 3f) continue;
                Vector3 r = transform.position - a.transform.position;
                r.y = 0f;
                if (r.sqrMagnitude > 13f * 13f) continue;
                Vector3 v = a.transform.forward * Mathf.Sign(a.Speed);
                if (Vector3.Dot(v, r) < -2f || Mathf.Abs(Vector3.Dot(Vector3.Cross(Vector3.up, v), r)) > a.HalfWidth + 2.5f) continue;
                da = a.transform.position;
                return true;
            }
            return false;
        }

        /// <summary>Da qui in poi è un passante come gli altri: scappa, e poi gira per la spiaggia.</summary>
        void Alzati()
        {
            m_inPiedi = true;
            m_posto.andato = true;
            m_posto.vera = null;
            m_ped.IsTalking = false;
            m_ped.Movement = Vector3.zero;
            m_ped.Petto = 1.05f;
            if (m_steso != null) Destroy(m_steso);
            transform.rotation = Quaternion.Euler(0f, transform.eulerAngles.y, 0f);
            m_cc.enabled = true;
            if (m_anim != null) m_anim.enabled = true;
            if (m_posto.posa <= GenteMare.Posa.Prono) m_ped.Gesto("Rialzati", 1.1f);
            else if (m_posto.InPosa) m_ped.Gesto("Sorpreso", 0.4f);
            m_passante.enabled = true;
            PedestrianManager.Adopt(m_passante);
            if (m_ossa == null) Destroy(this);
        }

        /// <summary>Chi sta steso resta dov'è; chi sta seduto o in piedi cade.</summary>
        void Muore()
        {
            m_inPiedi = true;
            m_posto.andato = true;
            m_posto.vera = null;
            if (m_steso != null) Destroy(m_steso);
            if (m_ossa == null || m_posto.posa <= GenteMare.Posa.Prono) { enabled = false; return; }
            if (m_anim == null) return;
            m_anim.enabled = true;
            m_anim.SetBool("Dead", true);
        }

        void LateUpdate()
        {
            if (m_ossa == null) return;
            if (m_inPiedi)
            {
                m_peso = Mathf.MoveTowards(m_peso, 0f, Time.deltaTime / Alzata);
                if (m_peso <= 0f) { Destroy(this); return; }
                float k = Mathf.SmoothStep(0f, 1f, m_peso);
                for (int i = 0; i < m_ossa.Length; i++)
                    if (m_ossa[i] != null) m_ossa[i].localRotation = Quaternion.Slerp(m_ossa[i].localRotation, m_rot[i], k);
                for (int i = 0; i < m_ferme.Length; i++)
                    if (m_ferme[i] != null) m_ferme[i].localPosition = Vector3.Lerp(m_ferme[i].localPosition, m_pos[i], k);
                return;
            }
            if (!m_mosso)
            {
                m_mosso = true;
                for (int i = 0; i < m_ossa.Length; i++) if (m_ossa[i] != null) m_ossa[i].localRotation = m_rot[i];
                for (int i = 0; i < m_ferme.Length; i++) if (m_ferme[i] != null) m_ferme[i].localPosition = m_pos[i];
            }
            // il respiro, e ogni tanto si guarda attorno (chi dorme a pancia sotto no)
            float t = Time.time + m_fase;
            Muovi(m_petto, Quaternion.Euler(Mathf.Sin(t * 1.5f) * 1.1f, 0f, 0f));
            if (m_posto.posa == GenteMare.Posa.Prono) return;
            float lato = (Mathf.PerlinNoise(t * 0.16f, m_fase) - 0.5f) * (m_posto.posa == GenteMare.Posa.Supino ? 24f : 64f);
            Muovi(m_collo, Quaternion.Euler(0f, lato * 0.4f, 0f));
            Muovi(m_testa, Quaternion.Euler(0f, lato * 0.6f, 0f));
        }

        void Muovi(int osso, Quaternion q)
        {
            if (osso >= 0 && m_ossa[osso] != null) m_ossa[osso].localRotation = m_rot[osso] * q;
        }
    }
}
