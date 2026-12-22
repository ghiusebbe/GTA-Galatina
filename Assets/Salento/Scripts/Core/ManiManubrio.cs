using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Chi guida una moto sta seduto sulla sella, stringe le manopole e tiene i piedi sulle pedane. La clip "Moto" è una seduta
    /// qualsiasi, con le mani sulle ginocchia e i piedi per terra: qui si china il busto quanto serve, si piegano braccia e
    /// gambe e si chiudono le dita. Le misure ("seat", "manubrio", "pedane", "gambe") sono in veicoli.json. La posa si calcola una volta per moto e personaggio, poi ogni
    /// fotogramma si rimette sopra l'animazione. La stessa matematica, in Python, è in Tools/pilota_moto.py (anteprime).
    /// Si aggiunge da solo in Ped.EnterVehicle.
    /// </summary>
    public class ManiManubrio : MonoBehaviour
    {
        static readonly int s_moto = Animator.StringToHash("Moto");
        static readonly Vector3 s_anche = new Vector3(0f, 0.5415f, -0.3315f);   // dove la clip seduta tiene le anche
        const float Teso = 0.93f;            // braccio al massimo quasi disteso: oltre, si china il busto
        const int BustoMax = 55;
        const float Spessore = 0.032f;       // dal polso al centro della manopola, sotto il palmo
        const float Pianta = 0.08f;          // dalla caviglia in avanti: il punto della suola che poggia sulla pedana
        const float Suola = 0.018f;          // la suola sta così sotto l'osso della punta
        const float Caviglia = 25f, PuntaMax = 35f;   // oltre questi gradi di stinco in avanti si abbassa la punta del piede

        // ossa: 0-4 corpo, 4 per gamba (destra, sinistra), poi 18 per braccio (destro, sinistro)
        static readonly string[] s_corpo =
        {
            "DEF-hips", "DEF-spine.001", "DEF-spine.002", "DEF-neck", "DEF-head",
            "DEF-thigh.R", "DEF-shin.R", "DEF-foot.R", "DEF-toe.R", "DEF-thigh.L", "DEF-shin.L", "DEF-foot.L", "DEF-toe.L"
        };
        static readonly string[] s_braccio =
        {
            "DEF-upper_arm", "DEF-forearm", "DEF-hand",
            "DEF-f_index.01", "DEF-f_index.02", "DEF-f_index.03", "DEF-f_middle.01", "DEF-f_middle.02", "DEF-f_middle.03",
            "DEF-f_ring.01", "DEF-f_ring.02", "DEF-f_ring.03", "DEF-f_pinky.01", "DEF-f_pinky.02", "DEF-f_pinky.03",
            "DEF-thumb.01", "DEF-thumb.02", "DEF-thumb.03"
        };
        const int GambaD = 5, GambaS = 9, Corpo = 13, Braccio = 18, Indice = 3, Medio = 6, Mignolo = 12, Pollice = 15;

        Ped m_ped;
        Animator m_anim;
        AnimatorCullingMode m_culling;
        Car m_car;                                // la moto per cui vale la posa calcolata
        readonly Transform[] m_ossa = new Transform[Corpo + Braccio * 2];
        readonly Quaternion[] m_posa = new Quaternion[Corpo + Braccio * 2];
        readonly Quaternion[] m_clip = new Quaternion[Corpo + Braccio * 2];
        Vector3 m_anche;
        bool m_complete;                          // lo scheletro ha tutte le ossa
        float m_peso;

        public static void Attacca(Ped ped)
        {
            var m = ped.GetComponent<ManiManubrio>();
            if (m == null) m = ped.gameObject.AddComponent<ManiManubrio>();
            m.m_ped = ped;
            m.m_car = null;
            m.m_peso = 0f;
            m.enabled = true;
        }

        void OnDisable() => Lascia();

        void LateUpdate()
        {
            var car = m_ped != null ? m_ped.CurrentVehicle : null;
            if (car == null || car.Manubrio == null) { enabled = false; return; }
            if (m_anim == null || m_anim != m_ped.Animatore) Prendi(m_ped.Animatore);   // anche dopo un cambio di vestito
            if (!m_complete) return;

            bool seduto = m_anim.GetCurrentAnimatorStateInfo(0).shortNameHash == s_moto && !m_anim.IsInTransition(0);
            m_peso = Mathf.MoveTowards(m_peso, seduto ? 1f : 0f, Time.deltaTime * 5f);
            if (m_car != car)
            {
                if (!seduto) { m_peso = 0f; return; }
                Calcola(car);
            }
            if (m_peso <= 0f) return;

            float w = Mathf.SmoothStep(0f, 1f, m_peso);
            m_ossa[0].localPosition = Vector3.Lerp(m_ossa[0].localPosition, m_anche, w);
            for (int i = 1; i < m_ossa.Length; i++)
                m_ossa[i].localRotation = Quaternion.Slerp(m_ossa[i].localRotation, m_posa[i], w);
        }

        void Prendi(Animator anim)
        {
            Lascia();
            m_car = null;
            m_peso = 0f;
            m_complete = false;
            m_anim = anim;
            if (anim == null) return;
            System.Array.Clear(m_ossa, 0, m_ossa.Length);
            foreach (var t in anim.GetComponentsInChildren<Transform>())
            {
                if (!t.name.StartsWith("DEF-")) continue;
                for (int i = 0; i < Corpo; i++) if (t.name == s_corpo[i]) m_ossa[i] = t;
                for (int i = 0; i < Braccio; i++)
                {
                    if (t.name.Length != s_braccio[i].Length + 2 || !t.name.StartsWith(s_braccio[i])) continue;
                    if (t.name.EndsWith(".R")) m_ossa[Corpo + i] = t;
                    else if (t.name.EndsWith(".L")) m_ossa[Corpo + Braccio + i] = t;
                }
            }
            m_complete = true;
            foreach (var o in m_ossa) if (o == null) { m_complete = false; return; }   // altro scheletro: resta la clip
            m_culling = anim.cullingMode;
            anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;   // la posa si calcola sulla clip: deve essere quella di adesso
        }

        void Lascia()
        {
            if (m_anim != null && m_complete) m_anim.cullingMode = m_culling;
            m_anim = null;
            m_complete = false;
        }

        static void Gira(Transform t, Quaternion q) => t.rotation = q * t.rotation;

        /// <summary>Mette in posa le ossa partendo dalla clip, si segna le rotazioni e rimette tutto com'era.</summary>
        void Calcola(Car car)
        {
            m_car = car;
            Vector3 ancheClip = m_ossa[0].localPosition;
            for (int i = 0; i < m_ossa.Length; i++) m_clip[i] = m_ossa[i].localRotation;

            var g = car.Manubrio;                 // manopola destra: capo interno e capo esterno, in metri sulla moto
            Vector3 interno = new Vector3(g[0], g[1], g[2]) - car.Seat, esterno = new Vector3(g[3], g[4], g[5]) - car.Seat;
            Vector3 destra = transform.right, su = transform.up, avanti = transform.forward;

            m_ossa[0].position = transform.TransformPoint(s_anche);
            var p = car.Pedane;                   // dove poggia la suola destra; la sinistra è allo specchio, se non ha le sue misure
            if (p != null)
            {
                Gamba(GambaD, 1f, new Vector3(p[0], p[1], p[2]) - car.Seat, car.Gambe, destra, su, avanti);
                Gamba(GambaS, -1f, (p.Length < 6 ? new Vector3(-p[0], p[1], p[2]) : new Vector3(p[3], p[4], p[5])) - car.Seat, car.Gambe, destra, su, avanti);
            }
            else
            {
                Gira(m_ossa[GambaD], Quaternion.AngleAxis(car.Gambe, su));    // carene larghe: ginocchia più aperte
                Gira(m_ossa[GambaS], Quaternion.AngleAxis(-car.Gambe, su));
            }
            Busto((interno + esterno) / 2f, destra);
            Mano(Corpo, 1f, interno, esterno, destra, su, avanti);
            Mano(Corpo + Braccio, -1f, interno, esterno, destra, su, avanti);

            m_anche = m_ossa[0].localPosition;
            for (int i = 0; i < m_ossa.Length; i++) m_posa[i] = m_ossa[i].localRotation;
            m_ossa[0].localPosition = ancheClip;
            for (int i = 0; i < m_ossa.Length; i++) m_ossa[i].localRotation = m_clip[i];
        }

        /// <summary>La pianta del piede sulla pedana, piatta; il ginocchio va in avanti, e in fuori di "gambe" gradi.</summary>
        void Gamba(int b, float lato, Vector3 pedana, float apri, Vector3 destra, Vector3 su, Vector3 avanti)
        {
            Transform coscia = m_ossa[b], ginocchio = m_ossa[b + 1], piede = m_ossa[b + 2];
            Quaternion piatto = piede.rotation;   // nella clip la suola è orizzontale
            float alta = Vector3.Dot(piede.position - m_ossa[b + 3].position, su) + Suola;
            Vector3 appoggio = transform.TransformPoint(pedana), pianta = avanti * Pianta - su * alta, a = coscia.position;
            Vector3 verso = (avanti + su).normalized + destra * (lato * Mathf.Tan(apri * Mathf.Deg2Rad));
            float l1 = Vector3.Distance(a, ginocchio.position), l2 = Vector3.Distance(ginocchio.position, piede.position);

            Vector3 caviglia = a, piega = a;
            float punta = 0f;                     // gradi: con lo stinco molto in avanti si alza il tallone
            for (int giro = 0; giro < 4; giro++)
            {
                Vector3 v = appoggio - Quaternion.AngleAxis(punta, destra) * pianta - a;
                float d = Mathf.Min(v.magnitude, (l1 + l2) * 0.995f);
                v.Normalize();
                float x = (l1 * l1 - l2 * l2 + d * d) / (2f * d);
                piega = a + v * x + Vector3.ProjectOnPlane(verso, v).normalized * Mathf.Sqrt(Mathf.Max(l1 * l1 - x * x, 0f));
                caviglia = a + v * d;
                if (giro == 3) break;             // la punta resta quella con cui si è trovata la caviglia
                Vector3 stinco = piega - caviglia;
                float inclina = Mathf.Atan2(Vector3.Dot(stinco, avanti), Vector3.Dot(stinco, su)) * Mathf.Rad2Deg;
                punta = Mathf.Clamp(inclina - Caviglia, 0f, PuntaMax);
            }
            Gira(coscia, Quaternion.FromToRotation(ginocchio.position - a, piega - a));
            Gira(ginocchio, Quaternion.FromToRotation(piede.position - ginocchio.position, caviglia - ginocchio.position));
            piede.rotation = Quaternion.AngleAxis(punta, destra) * piatto;
        }

        /// <summary>Si china in avanti finché le braccia arrivano alla manopola restando un po' piegate; la testa guarda la strada.</summary>
        void Busto(Vector3 manopola, Vector3 destra)
        {
            Transform spalla = m_ossa[Corpo], gomito = m_ossa[Corpo + 1], mano = m_ossa[Corpo + 2];
            float braccio = Vector3.Distance(spalla.position, gomito.position) + Vector3.Distance(gomito.position, mano.position);
            float voluto = braccio * Teso + Vector3.Distance(mano.position, m_ossa[Corpo + Medio].position) * 0.7f;
            Vector3 perno = transform.InverseTransformPoint(m_ossa[1].position);
            Vector3 destraSp = transform.InverseTransformPoint(spalla.position);
            Vector3 mezzo = (destraSp + transform.InverseTransformPoint(m_ossa[Corpo + Braccio].position)) / 2f - perno;
            float lato = Mathf.Abs(manopola.x) - Mathf.Abs(destraSp.x);
            int gradi = 0;
            for (; gradi < BustoMax; gradi++)
            {
                Vector3 d = manopola - perno - Quaternion.AngleAxis(gradi, Vector3.right) * mezzo;
                if (d.y * d.y + d.z * d.z + lato * lato <= voluto * voluto) break;
            }
            if (gradi == 0) return;
            Gira(m_ossa[1], Quaternion.AngleAxis(gradi * 0.6f, destra));
            Gira(m_ossa[2], Quaternion.AngleAxis(gradi * 0.4f, destra));
            Gira(m_ossa[3], Quaternion.AngleAxis(gradi * -0.45f, destra));
            Gira(m_ossa[4], Quaternion.AngleAxis(gradi * -0.4f, destra));
        }

        void Mano(int b, float lato, Vector3 interno, Vector3 esterno, Vector3 destra, Vector3 su, Vector3 avanti)
        {
            Transform spalla = m_ossa[b], gomito = m_ossa[b + 1], mano = m_ossa[b + 2], medio = m_ossa[b + Medio];
            interno.x *= lato; esterno.x *= lato;
            Vector3 capo = transform.TransformPoint(interno), punta = transform.TransformPoint(esterno);
            Vector3 barra = (punta - capo).normalized, centro = (capo + punta) / 2f, s = spalla.position;
            float l1 = Vector3.Distance(s, gomito.position), l2 = Vector3.Distance(gomito.position, mano.position);
            float palmoLungo = Vector3.Distance(mano.position, medio.position);

            // la mano continua la linea dell'avambraccio, di traverso alla manopola, col palmo sotto
            Vector3 arriva = centro - s, dita = arriva, palmo = -su, polso = centro, piega = s;
            for (int giro = 0; giro < 3; giro++)
            {
                dita = Vector3.ProjectOnPlane(arriva, barra).normalized;
                palmo = lato * Vector3.Cross(dita, -barra);
                polso = centro - dita * (palmoLungo * 0.95f) - palmo * Spessore;
                Vector3 v = polso - s;
                float d = Mathf.Min(v.magnitude, (l1 + l2) * 0.995f);
                v.Normalize();
                float x = (l1 * l1 - l2 * l2 + d * d) / (2f * d);
                Vector3 fuori = Vector3.ProjectOnPlane(destra * (lato * 0.55f) - su - avanti * 0.25f, v).normalized;   // gomiti in basso e in fuori
                piega = s + v * x + fuori * Mathf.Sqrt(Mathf.Max(l1 * l1 - x * x, 0f));
                polso = s + v * d;
                arriva = polso - piega;
            }
            Gira(spalla, Quaternion.FromToRotation(gomito.position - s, piega - s));
            Gira(gomito, Quaternion.FromToRotation(mano.position - gomito.position, polso - gomito.position));

            // metà della torsione la fa l'avambraccio, se no il polso si strizza
            Quaternion q = GiraMano(b, lato, dita, palmo);
            Vector3 asse = (polso - piega).normalized;
            Vector3 nocche = m_ossa[b + Indice].position - m_ossa[b + Mignolo].position;
            float torsione = Vector3.SignedAngle(Vector3.ProjectOnPlane(nocche, asse), Vector3.ProjectOnPlane(q * nocche, asse), asse);
            Gira(gomito, Quaternion.AngleAxis(torsione * 0.5f, asse));
            Gira(mano, GiraMano(b, lato, dita, palmo));

            Vector3 traverso = Vector3.Cross(dita, palmo).normalized;
            for (int f = Indice; f < Pollice; f += 3)
            {
                Punta(b + f, Verso(dita, palmo, 40f));
                Punta(b + f + 1, Verso(dita, palmo, 115f));
                Gira(m_ossa[b + f + 2], Quaternion.AngleAxis(60f, traverso));
            }
            // il pollice passa sotto la manopola e risale davanti
            Vector3 sotto = dita * 0.95f + palmo * 0.25f;
            Punta(b + Pollice, dita * 0.6f - barra * 0.45f + palmo * 0.65f);
            Punta(b + Pollice + 1, sotto);
            Gira(m_ossa[b + Pollice + 2], Quaternion.FromToRotation(sotto, dita - palmo));
        }

        /// <summary>La rotazione che porta la mano, com'è adesso, con le dita e il palmo nelle direzioni volute.</summary>
        Quaternion GiraMano(int b, float lato, Vector3 dita, Vector3 palmo)
        {
            Vector3 f = m_ossa[b + Medio].position - m_ossa[b + 2].position;
            Vector3 p = lato * Vector3.Cross(f, m_ossa[b + Indice].position - m_ossa[b + Mignolo].position);
            return Quaternion.LookRotation(dita, palmo) * Quaternion.Inverse(Quaternion.LookRotation(f, p));
        }

        static Vector3 Verso(Vector3 dita, Vector3 palmo, float gradi) =>
            dita * Mathf.Cos(gradi * Mathf.Deg2Rad) + palmo * Mathf.Sin(gradi * Mathf.Deg2Rad);

        /// <summary>Gira l'osso i perché il successivo stia nella direzione voluta.</summary>
        void Punta(int i, Vector3 verso) =>
            Gira(m_ossa[i], Quaternion.FromToRotation(m_ossa[i + 1].position - m_ossa[i].position, verso));
    }
}
