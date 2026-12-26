using System;
using System.Collections.Generic;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Una persona seduta a un tavolo da gioco. La posa di partenza è in posa_carte.json (Tools/posa_carte.py), osso per osso; qui si
    /// muovono le mani, che vanno dove dice chi comanda il tavolo, il busto, che si china quando la destra non ci arriva, e la testa, che
    /// guarda le carte, il tavolo o l'altro. Le prese sulle carte sono in PosaCarte.Prese.cs. Chi sta seduto ha l'Animator
    /// spento. Chi beve porta il bicchiere alla bocca, barcolla, e se esagera crolla sul tavolo. Usata da TavoloBriscola e TavoloPatrunu.
    /// </summary>
    [DefaultExecutionOrder(60)]
    public partial class PosaCarte : MonoBehaviour
    {
        /// <summary>Dal personaggio al centro del sedile: la clip tiene le anche così, dietro ai piedi.</summary>
        public const float Anche = 0.3315f;
        const float BustoMax = 34f, Teso = 0.97f, Alzata = 0.6f;

        [Serializable] class Dati { public List<string> ossa = new List<string>(), ferme = new List<string>(); public List<float> pos = new List<float>(), rot = new List<float>(); }
        static Dati s_dati;

        // ossa di un braccio: braccio, avambraccio, mano e tre per dito (indice, medio, anulare, mignolo, pollice)
        const int Mano = 2, Indice = 3, Medio = 6, Mignolo = 12, Pollice = 15, Braccio = 18;
        static readonly string[] s_braccio =
        {
            "DEF-upper_arm", "DEF-forearm", "DEF-hand", "DEF-f_index.0", "DEF-f_middle.0", "DEF-f_ring.0", "DEF-f_pinky.0", "DEF-thumb.0"
        };

        Transform[] m_ossa, m_ferme;
        Quaternion[] m_rot;
        Vector3[] m_pos;
        readonly Transform[] m_destro = new Transform[Braccio], m_sinistro = new Transform[Braccio];
        Transform m_schiena, m_schiena2, m_petto, m_collo, m_testa, m_clavicolaD, m_clavicolaS;
        // le dita: posate sul tavolo, a pinza, attorno al manico del rsulu e al bicchiere
        readonly Quaternion[] m_posate = new Quaternion[Braccio], m_pinza = new Quaternion[Braccio], m_posateS = new Quaternion[Braccio], m_manico = new Quaternion[Braccio], m_bicchiere = new Quaternion[Braccio];
        Vector3 m_presa;             // dal polso al punto fra pollice e indice, nello spazio della mano a pinza
        Vector3 m_palmo, m_fuori;    // dal polso alle nocche, e da lì in fuori dal palmo: dove sta l'asse di quello che la mano impugna
        Ped m_ped;
        Animator m_anim;
        CharacterController m_cc;
        float m_busto, m_su, m_giu, m_suVa, m_giuVa, m_fase, m_peso = 1f;
        bool m_alzato;

        /// <summary>Dove arriva la punta delle dita della destra quando prende una cosa che non è una carta, e quanto ci va (0 = mano posata sul tavolo).</summary>
        public Vector3 Destra;
        public float Tende;
        /// <summary>Che cosa guarda, nel mondo.</summary>
        public Vector3 Guarda;
        public bool Parla;
        /// <summary>Quanto è alto il tavolo, nel mondo: mani e dita ci si appoggiano sopra e non ci entrano mai.</summary>
        public float Piano = float.NegativeInfinity;
        /// <summary>Di quanto si alza il polso per chi ha le maniche grosse, che se no entrano nel bordo del tavolo.</summary>
        public float Manica;
        /// <summary>La destra impugna un bicchiere, o il manico della brocca, invece di pinzare una carta: Destra è il punto sul suo asse, Asse il suo
        /// verso in su, Grosso il raggio.</summary>
        public float Impugna, Grosso = GrossoBicchiere;
        public const float GrossoBicchiere = 0.031f, GrossoManico = 0.010f;
        const float SpessoPalmo = 0.013f, AvantiPresa = 0.014f;      // dall'osso delle nocche alla pelle del palmo; l'asse sta un po' verso le dita
        public Vector3 Asse = Vector3.up;
        /// <summary>Da 0 a 1: la testa indietro di chi manda giù, quanto ha bevuto, e quanto è crollato sul tavolo.</summary>
        public float Beve, Sbronzo, Crolla;

        /// <summary>Dove sono le labbra.</summary>
        public Vector3 Bocca => m_testa.position + m_testa.rotation * m_bocca;
        public Vector3 Fronte => m_testa.position + transform.up * 0.08f;
        static readonly Vector3 s_bocca = new Vector3(0f, 0.021f, 0.123f);      // dall'osso della testa, coi versi della persona
        Vector3 m_bocca;                                                        // la stessa, coi versi dell'osso, che ha il davanti dietro

        /// <summary>Gli occhi, per la visuale di chi gioca: seguono il busto quando si china.</summary>
        public Vector3 Occhi => m_collo.position + transform.up * 0.2f + transform.forward * 0.05f;

        static readonly Vector3 s_posata = new Vector3(0.2f, 0f, -0.055f);      // la destra a riposo (il polso), rispetto a chi è seduto; l'altezza è Polso sopra il piano
        const float Polso = 0.037f, Spalla = 0.11f, GomitoPosato = 0.063f, GradiAlzata = 14f;
        const int Alzate = 6;
        const float Storce = 32f;                 // quanto si gira il petto per allungarsi dall'altra parte
        float m_storce;

        /// <summary>Mette seduto un personaggio; 'sedile' è il centro della sedia, a terra. null se lo scheletro è un altro.</summary>
        public static PosaCarte Siedi(Ped ped, Vector3 sedile, Quaternion giro)
        {
            var p = ped.gameObject.AddComponent<PosaCarte>();
            if (p.Prendi(ped, sedile + giro * Vector3.forward * Anche, giro)) return p;
            DestroyImmediate(p);
            return null;
        }

        bool Prendi(Ped ped, Vector3 dove, Quaternion giro)
        {
            if (s_dati == null)
            {
                var t = Resources.Load<TextAsset>("Salento/posa_carte");
                if (t == null) return false;
                s_dati = JsonUtility.FromJson<Dati>(t.text);
            }
            m_ped = ped;
            m_anim = ped.Animatore;
            m_cc = GetComponent<CharacterController>();
            if (m_anim == null) return false;
            var osso = new Dictionary<string, Transform>();
            foreach (var t in GetComponentsInChildren<Transform>()) osso[t.name] = t;
            m_ossa = new Transform[s_dati.ossa.Count];
            m_rot = new Quaternion[m_ossa.Length];
            for (int i = 0; i < m_ossa.Length; i++)
            {
                if (!osso.TryGetValue(s_dati.ossa[i], out m_ossa[i])) return false;
                m_rot[i] = new Quaternion(s_dati.rot[i * 4], s_dati.rot[i * 4 + 1], s_dati.rot[i * 4 + 2], s_dati.rot[i * 4 + 3]).normalized;
            }
            m_ferme = new Transform[s_dati.ferme.Count];
            m_pos = new Vector3[m_ferme.Length];
            for (int i = 0; i < m_ferme.Length; i++)
            {
                m_ferme[i] = osso[s_dati.ferme[i]];
                m_pos[i] = new Vector3(s_dati.pos[i * 3], s_dati.pos[i * 3 + 1], s_dati.pos[i * 3 + 2]);
            }
            Trova(osso, m_destro, ".R");
            Trova(osso, m_sinistro, ".L");
            m_dx = new Mossa { b = m_destro, lato = 1f };
            m_sx = new Mossa { b = m_sinistro, lato = -1f };
            m_schiena = osso["DEF-spine.001"]; m_schiena2 = osso["DEF-spine.002"]; m_petto = osso["DEF-spine.003"];
            m_clavicolaD = osso["DEF-shoulder.R"]; m_clavicolaS = osso["DEF-shoulder.L"];
            m_collo = osso["DEF-neck"]; m_testa = osso["DEF-head"];

            m_anim.enabled = false;
            if (m_cc != null) m_cc.enabled = false;
            transform.SetPositionAndRotation(dove, giro);
            foreach (var r in GetComponentsInChildren<SkinnedMeshRenderer>()) r.updateWhenOffscreen = true;    // le mani escono dall'ingombro di chi sta in piedi
            m_fase = dove.x * 1.7f + dove.z;
            Base();
            PrendiDita();
            Guarda = transform.position + transform.forward * 1.4f + transform.up * 1.2f;
            m_su = m_giu = 0f;
            return true;
        }

        static void Trova(Dictionary<string, Transform> osso, Transform[] b, string lato)
        {
            for (int i = 0; i < 3; i++) b[i] = osso[s_braccio[i] + lato];
            for (int d = 0; d < 5; d++) for (int k = 0; k < 3; k++) b[Indice + d * 3 + k] = osso[s_braccio[3 + d] + (k + 1) + lato];
        }

        void Base()
        {
            for (int i = 0; i < m_ossa.Length; i++) m_ossa[i].localRotation = m_rot[i];
            for (int i = 0; i < m_ferme.Length; i++) m_ferme[i].localPosition = m_pos[i];
        }

        /// <summary>Le mani si preparano una volta: le dita si piegano rispetto al palmo e si segnano le rotazioni locali.</summary>
        void PrendiDita()
        {
            Dita(m_destro, 1f, new[] { 10f, 24f, 16f }, 0f, 0.45f, 0.25f, m_posate);
            Dita(m_sinistro, -1f, new[] { 10f, 24f, 16f }, 0f, 0.45f, 0.25f, m_posateS);
            Dita(m_destro, 1f, new[] { 34f, 46f, 18f }, 9f, 0.62f, 1.05f, m_pinza);
            Vector3 indice = Polpastrello(m_destro, Indice), pollice = Polpastrello(m_destro, Pollice);
            m_presa = Quaternion.Inverse(m_destro[Mano].rotation) * ((indice + pollice) * 0.5f - m_destro[Mano].position);
            Stringe(m_destro, GrossoManico, m_manico);
            Stringe(m_destro, GrossoBicchiere, m_bicchiere);
            Assi(m_destro, 1f, out var dita, out var palmo);
            m_palmo = Quaternion.Inverse(m_destro[Mano].rotation) * (Nocche(m_destro) + dita * AvantiPresa - m_destro[Mano].position);
            m_fuori = Quaternion.Inverse(m_destro[Mano].rotation) * palmo;
            FaiPrese();
            Base();
            m_bocca = Quaternion.Inverse(m_testa.rotation) * (transform.rotation * s_bocca);
        }

        /// <summary>La punta del dito: l'ultimo osso va avanti nello stesso verso (nel suo spazio) in cui il secondo porta a lui.</summary>
        static Vector3 Polpastrello(Transform[] b, int dito) => b[dito + 2].position + b[dito + 2].rotation * b[dito + 2].localPosition.normalized * 0.018f;

        /// <summary>
        /// Ogni dito sta sopra il tavolo: se la parte più bassa è sotto il piano la nocca lo alza. 'posa' da 0 a 1 = quanto le dita
        /// che stanno per aria vanno anche giù, fino a toccarlo (mano a riposo).
        /// </summary>
        void Appoggia(Transform[] b, float posa)
        {
            if (float.IsNegativeInfinity(Piano)) return;
            Vector3 su = Vector3.up;
            Assi(b, b == m_destro ? 1f : -1f, out var dita, out var palmo);
            Vector3 stende = Vector3.ProjectOnPlane(Vector3.Cross(palmo, dita), su);      // girandoci attorno il dito si stende
            float stesa = stende.magnitude;
            for (int d = Indice; d < Braccio; d += 3)
            {
                float grosso = d == Pollice ? 0.009f : 0.0068f, meta = 0f;
                for (int giri = 0; giri < 4; giri++)
                {
                    Vector3 nocca = b[d].position, basso = Polpastrello(b, d);
                    float sopra = basso.y - grosso;
                    for (int k = 1; k < 3; k++)
                    {
                        float y = b[d + k].position.y - grosso - 0.0015f;
                        if (y < sopra) { sopra = y; basso = b[d + k].position; }
                    }
                    if (giri == 0) meta = sopra <= Piano ? Piano : sopra - Mathf.Min(sopra - Piano, 0.05f) * posa;
                    float manca = meta - sopra;
                    if (Mathf.Abs(manca) < 0.0003f) break;
                    // si gira attorno alla nocca dalla parte più corta; se il dito è a piombo, da quella che lo stende
                    Vector3 v = basso - nocca, piatto = new Vector3(v.x, 0f, v.z);
                    Vector3 asse = (stende + Vector3.Cross(piatto, su) * ((1f - stesa) / Mathf.Max(v.magnitude, 0.01f))).normalized;
                    float sale = Vector3.Cross(asse, v).y, raggio = new Vector2(v.y, sale).magnitude;
                    if (raggio < 0.005f) break;
                    float fase = Mathf.Atan2(sale, v.y);
                    if (fase < -2.85f) fase += Mathf.PI * 2f;
                    float angolo = fase - Mathf.Sign(fase) * Mathf.Acos(Mathf.Clamp((v.y + manca) / raggio, -1f, 1f));
                    Gira(b[d], Quaternion.AngleAxis(Mathf.Clamp(angolo, -1.2f, 1.2f) * Mathf.Rad2Deg, asse));
                }
            }
        }

        /// <summary>Piega le dita di 'piega' gradi a nocca (di 'chiude' in più ogni dito verso il mignolo); il pollice va in avanti e sotto il palmo.</summary>
        static void Dita(Transform[] b, float lato, float[] piega, float chiude, float avanti, float sotto, Quaternion[] segna)
        {
            Assi(b, lato, out var dita, out var palmo);
            Vector3 fuori = Vector3.Cross(dita, palmo) * -lato;      // dalla parte del pollice
            for (int d = 0; d < 4; d++)
            {
                float g = chiude * d;
                for (int k = 0; k < 2; k++)
                {
                    g += piega[k];
                    Transform o = b[Indice + d * 3 + k], poi = b[Indice + d * 3 + k + 1];
                    Vector3 verso = dita * Mathf.Cos(g * Mathf.Deg2Rad) + palmo * Mathf.Sin(g * Mathf.Deg2Rad);
                    Gira(o, Quaternion.FromToRotation(poi.position - o.position, verso));
                }
                Gira(b[Indice + d * 3 + 2], Quaternion.AngleAxis(piega[2], Vector3.Cross(dita, palmo)));
            }
            Punta(b, Pollice, fuori * 0.55f + dita * avanti + palmo * sotto);
            Punta(b, Pollice + 1, fuori * 0.05f + dita * (avanti + 0.35f) + palmo * sotto * 0.55f);
            Gira(b[Pollice + 2], Quaternion.FromToRotation(dita, dita - fuori * 0.35f));
            for (int i = Indice; i < Braccio; i++) segna[i] = b[i].localRotation;
        }

        static Vector3 Nocche(Transform[] b) => (b[Indice].position + b[Mignolo].position) * 0.5f;

        /// <summary>
        /// La destra attorno a una cosa tonda di raggio 'grosso', con l'asse di traverso al palmo: ogni pezzo di dito è tangente, così le dita
        /// la avvolgono da una parte e il pollice dall'altra e non ci entrano mai.
        /// </summary>
        static void Stringe(Transform[] b, float grosso, Quaternion[] segna)
        {
            Assi(b, 1f, out var dita, out var palmo);
            Vector3 fuori = Vector3.Cross(palmo, dita), asse = Nocche(b) + dita * AvantiPresa + palmo * (grosso + SpessoPalmo);
            for (int d = Indice; d < Braccio; d += 3)
            {
                bool pollice = d == Pollice;
                float g = pollice ? 90f : 0f, giro = pollice ? -1f : 1f;
                for (int k = 0; k < 3; k++)
                {
                    Transform o = b[d + k];
                    Vector3 v = asse - o.position;
                    float x = Vector3.Dot(v, dita), y = Vector3.Dot(v, palmo), r = grosso + (pollice ? 0.011f : 0.0095f);
                    float verso = Mathf.Atan2(y, x) * Mathf.Rad2Deg - giro * Mathf.Asin(Mathf.Clamp01(r / new Vector2(x, y).magnitude)) * Mathf.Rad2Deg;
                    g = pollice ? Mathf.Clamp(verso, g - 60f, g + 10f) : Mathf.Clamp(verso, g, g + 75f);
                    Vector3 va = dita * Mathf.Cos(g * Mathf.Deg2Rad) + palmo * Mathf.Sin(g * Mathf.Deg2Rad);
                    if (pollice && k == 0) va += fuori * 0.45f;
                    Vector3 era = k < 2 ? b[d + k + 1].position - o.position : o.rotation * o.localPosition;
                    Gira(o, Quaternion.FromToRotation(era, va));
                }
            }
            for (int i = Indice; i < Braccio; i++) segna[i] = b[i].localRotation;
        }

        static void Punta(Transform[] b, int i, Vector3 verso) => Gira(b[i], Quaternion.FromToRotation(b[i + 1].position - b[i].position, verso));
        static void Gira(Transform t, Quaternion q) => t.rotation = q * t.rotation;

        static void Assi(Transform[] b, float lato, out Vector3 dita, out Vector3 palmo)
        {
            dita = (b[Medio].position - b[Mano].position).normalized;
            palmo = (lato * Vector3.Cross(dita, b[Indice].position - b[Mignolo].position)).normalized;
        }

        /// <summary>Si alza: le ossa tornano piano alle animazioni, poi questo componente se ne va da solo.</summary>
        public void Alzati(bool subito)
        {
            m_alzato = true;
            m_testa.localScale = Vector3.one;
            if (m_anim != null) m_anim.enabled = true;
            if (m_cc != null) m_cc.enabled = true;
            foreach (var r in GetComponentsInChildren<SkinnedMeshRenderer>()) r.updateWhenOffscreen = false;
            if (subito) { enabled = false; Destroy(this); }
        }

        /// <summary>La testa di chi gioca sparisce quando la visuale è nei suoi occhi.</summary>
        public void Testa(bool si) => m_testa.localScale = si ? Vector3.one : Vector3.one * 0.0001f;

        void LateUpdate()
        {
            if (m_alzato)
            {
                m_peso = Mathf.MoveTowards(m_peso, 0f, Time.deltaTime / Alzata);
                if (m_peso <= 0f) { Destroy(this); return; }
                float k = Mathf.SmoothStep(0f, 1f, m_peso);
                for (int i = 0; i < m_ossa.Length; i++) m_ossa[i].localRotation = Quaternion.Slerp(m_ossa[i].localRotation, m_rot[i], k);
                for (int i = 0; i < m_ferme.Length; i++) m_ferme[i].localPosition = Vector3.Lerp(m_ferme[i].localPosition, m_pos[i], k);
                return;
            }
            Posa(Time.deltaTime);
        }

        void Posa(float dt)
        {
            Base();
            Vector3 destra = transform.right, su = transform.up, avanti = transform.forward;
            float t = Time.time + m_fase;
            float respiro = Mathf.Sin(t * 1.5f);
            float crolla = Mathf.SmoothStep(0f, 1f, Crolla), ondeggia = Sbronzo * (1f - crolla);
            if (ondeggia > 0f)
                Gira(m_schiena, Quaternion.AngleAxis(Mathf.Sin(t * 0.83f) * 6f * ondeggia, avanti) * Quaternion.AngleAxis((2f + Mathf.Sin(t * 0.57f) * 4f) * ondeggia, destra));

            // la destra: posata, o a pinza sulla carta. Le due pose della mano si mescolano, la punta delle dita resta sul bersaglio
            float tende = Mathf.SmoothStep(0f, 1f, Tende);
            Quaternion presa = Verso(avanti * 0.55f - destra * 0.5f - su * 0.62f, -su * 0.75f - avanti * 0.3f - destra * 0.35f);
            float impugna = Mathf.SmoothStep(0f, 1f, Impugna), largo = Mathf.InverseLerp(GrossoManico, GrossoBicchiere, Grosso);
            m_dx.scosta = Vector3.zero;
            if (impugna > 0f)
            {
                // il palmo di fianco a quello che si stringe, il pollice dalla parte di sopra, le dita nel verso in cui arriva l'avambraccio
                Vector3 dita = Vector3.ProjectOnPlane(m_dx.viva ? Destra - m_dx.gomito : avanti * 0.8f - destra * 0.6f, Asse).normalized;
                Vector3 palmo = Vector3.Cross(dita, Asse);
                presa = Quaternion.Slerp(presa, Verso(dita, palmo), impugna);
                m_dx.scosta = (su * (2f * largo) - palmo * 1.6f) * (Grosso * impugna * tende);      // al bicchiere ci si arriva da sopra agli altri
            }
            Quaternion posata = Verso(avanti * 0.9f - destra * 0.42f - su * 0.1f, -su);
            Quaternion mano = Quaternion.Slerp(posata, presa, tende);
            Assi(m_destro, 1f, out var d0, out var p0);
            m_dx.verso = Quaternion.Inverse(m_destro[Mano].rotation) * d0;
            Quaternion giro = mano * Quaternion.Inverse(Quaternion.LookRotation(d0, p0)) * m_destro[Mano].rotation;      // com'è girato l'osso con la mano così
            Assi(m_sinistro, -1f, out var ds, out var ps);
            m_sx.verso = Quaternion.Inverse(m_sinistro[Mano].rotation) * ds;
            Quaternion sciolta = Quaternion.Inverse(Quaternion.LookRotation(ds, ps)) * m_sinistro[Mano].rotation;
            float alto = float.IsNegativeInfinity(Piano) ? transform.position.y + 0.77f : Piano;
            Vector3 riposo = transform.TransformPoint(s_posata), prende = Destra;
            riposo.y = alto + Polso + Manica;
            prende.y = Mathf.Max(prende.y, alto + 0.012f);       // la carta si tocca da sopra
            Vector3 punto = Vector3.Lerp(m_presa, m_palmo + m_fuori * (Grosso + SpessoPalmo), impugna);      // dal polso a quello che tocca
            Vector3 polso = Vector3.Lerp(riposo, prende - giro * punto, tende) + su * (Mathf.Sin(tende * Mathf.PI) * 0.03f);
            Passa(m_dx, dt, ref polso, ref giro);

            Busto(polso, destra);
            Gira(m_petto, Quaternion.AngleAxis(respiro * 0.8f, destra));
            if (crolla > 0f)
            {
                // si piega sul bordo del tavolo e ci appoggia la testa, un po' verso la sua sinistra: in mezzo ci sono i bicchieri
                Quaternion voltato = Quaternion.AngleAxis(-25f * crolla, su);
                Vector3 perno = voltato * destra;
                Gira(m_schiena, Quaternion.AngleAxis(crolla * 22f, perno) * voltato);
                Gira(m_schiena2, Quaternion.AngleAxis(crolla * 21f, perno));
                Gira(m_petto, Quaternion.AngleAxis(crolla * 14f, perno));
                Gira(m_collo, Quaternion.AngleAxis(crolla * 38f, perno));
                polso = Vector3.Lerp(polso, transform.TransformPoint(new Vector3(0.2f, 0f, 0.14f)) + su * (alto + Polso + Manica - transform.position.y), crolla);
            }

            var tronco = new Tronco(m_schiena.position, m_petto.position, Quaternion.AngleAxis(-m_storce, su) * destra);
            Arto(m_clavicolaD, m_dx, polso, giro, destra, su, avanti, crolla, alto + GomitoPosato, tronco, dt);
            for (int i = Indice; i < Braccio; i++)
            {
                Quaternion dito = m_pinza[i];
                if (impugna > 0f) dito = Quaternion.Slerp(dito, Quaternion.Slerp(m_manico[i], m_bicchiere[i], largo), impugna);
                m_destro[i].localRotation = PassaDito(m_dx, i, Quaternion.Slerp(m_posate[i], dito, tende), m_posate[i]);
            }
            Sporge(m_dx);
            Appoggia(m_destro, m_dx.Posata(tende, dt));

            // la sinistra: posata come la destra, o a reggere ventaglio e mazzo
            Vector3 polsoS = transform.TransformPoint(new Vector3(-s_posata.x, 0f, s_posata.z));
            polsoS.y = alto + Polso + Manica;
            Quaternion manoS = Verso(avanti * 0.9f + destra * 0.42f - su * 0.1f, -su) * sciolta;
            Passa(m_sx, dt, ref polsoS, ref manoS);
            polsoS += su * (respiro * 0.001f);
            if (crolla > 0f) polsoS = Vector3.Lerp(polsoS, transform.TransformPoint(new Vector3(-0.232f, 0f, 0.135f)) + su * (alto + Polso + Manica - transform.position.y), crolla);
            Arto(m_clavicolaS, m_sx, polsoS, manoS, destra, su, avanti, crolla, alto + GomitoPosato, tronco, dt);
            for (int i = Indice; i < Braccio; i++) m_sinistro[i].localRotation = PassaDito(m_sx, i, m_posateS[i], m_posateS[i]);
            Sporge(m_sx);
            Appoggia(m_sinistro, m_sx.Posata(0f, dt));

            // la testa: 40% il collo, 60% la testa; chi parla la muove un po'
            Vector3 v = transform.InverseTransformDirection(Guarda - m_testa.position);
            if (crolla > 0f) v = Vector3.Lerp(v, new Vector3(0.9f, -0.25f, 0.6f), crolla);
            float lato = Mathf.Clamp(Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg, -65f, 65f);
            float giu = Mathf.Clamp(Mathf.Atan2(-v.y, new Vector2(v.x, v.z).magnitude) * Mathf.Rad2Deg, -30f, 42f) * 0.8f - m_busto * 0.8f;
            giu += ondeggia * 8f - Beve * 17f;      // il mento va su per bere, e giù a chi ha bevuto troppo
            if (Parla) giu += Mathf.Sin(t * 7f) * 2.2f + Mathf.Sin(t * 3.1f) * 2f;
            m_su = Insegue(m_su, lato + (Mathf.PerlinNoise(t * 0.3f, m_fase) - 0.5f) * 6f, ref m_suVa, 9f, dt);
            m_giu = Insegue(m_giu, giu, ref m_giuVa, 9f, dt);
            Gira(m_collo, Quaternion.AngleAxis(m_su * 0.4f + m_storce, su) * Quaternion.AngleAxis(m_giu * 0.4f, destra));      // il petto si gira, lo sguardo no
            Gira(m_testa, Quaternion.AngleAxis(m_su * 0.6f, su) * Quaternion.AngleAxis(m_giu * 0.6f, destra));
            if (ondeggia > 0f) Gira(m_testa, Quaternion.AngleAxis(Mathf.Sin(t * 0.71f + 1f) * 11f * ondeggia, avanti));
        }

        static Quaternion Verso(Vector3 dita, Vector3 palmo) => Quaternion.LookRotation(dita, palmo);

        /// <summary>Va dietro a un valore senza strappi: parte piano, arriva piano e non passa oltre.</summary>
        public static float Insegue(float ora, float meta, ref float va, float svelto, float dt)
        {
            float d = ora - meta, tira = va + svelto * d, k = Mathf.Exp(-svelto * dt);
            va = (va - svelto * tira * dt) * k;
            return meta + (d + tira * dt) * k;
        }

        /// <summary>
        /// Si china quanto basta perché la destra arrivi, coi numeri giusti per ogni corporatura. Comincia un po' prima che il braccio sia
        /// teso, così la schiena parte piano.
        /// </summary>
        void Busto(Vector3 polso, Vector3 destra)
        {
            // per arrivare dalla parte sinistra porta avanti la spalla, se no il braccio passerebbe nel petto
            m_storce = Storce * Passo((0.1f - Vector3.Dot(polso - transform.position, destra)) / 0.36f);
            if (m_storce > 0f)
            {
                Gira(m_schiena2, Quaternion.AngleAxis(-m_storce * 0.5f, transform.up));
                Gira(m_petto, Quaternion.AngleAxis(-m_storce * 0.5f, transform.up));
            }
            Vector3 spalla = m_destro[0].position, perno = m_schiena.position;
            float lungo = ((m_destro[1].position - spalla).magnitude + (m_destro[2].position - m_destro[1].position).magnitude) * Teso;
            const float Morbido = 0.045f;
            float serve = (polso - spalla).magnitude, da = 0f, a = BustoMax;
            lungo -= Morbido * Mathf.Log(1f + Mathf.Exp((lungo - serve) / Morbido));
            if (lungo > serve - 0.0002f) a = 0f;
            for (int i = 0; i < 14 && a > 0f; i++)
            {
                float m = (da + a) * 0.5f;
                if ((polso - perno - Quaternion.AngleAxis(m, destra) * (spalla - perno)).sqrMagnitude <= lungo * lungo) a = m; else da = m;
            }
            m_busto = a;
            if (a <= 0f) return;
            Gira(m_schiena, Quaternion.AngleAxis(a * 0.6f, destra));
            Gira(m_schiena2, Quaternion.AngleAxis(a * 0.4f, destra));
        }

        /// <summary>L'ingombro del busto, dal bacino al collo: un cilindro ovale che segue la schiena.</summary>
        readonly struct Tronco
        {
            const float Largo = 0.205f, Fondo = 0.16f, Avanti = 0.025f, Alto = 0.46f;
            readonly Vector3 m_da, m_asse, m_destra, m_avanti;

            public Tronco(Vector3 da, Vector3 petto, Vector3 destra)
            {
                m_da = da;
                m_asse = (petto - da).normalized;
                m_destra = Vector3.ProjectOnPlane(destra, m_asse).normalized;
                m_avanti = Vector3.Cross(m_destra, m_asse);
            }

            /// <summary>Quanto costa tenere lì un pezzo di braccio grosso 'raggio': niente se sta fuori, poi sempre di più.</summary>
            public float Entra(Vector3 p, float raggio)
            {
                p -= m_da;
                float h = Vector3.Dot(p, m_asse), x = Vector3.Dot(p, m_destra) / Largo, z = (Vector3.Dot(p, m_avanti) - Avanti) / Fondo;
                float r = Mathf.Sqrt(x * x + z * z) + 0.0001f;
                float fuori = r * (r - 1f) / Mathf.Sqrt(x * x / (Largo * Largo) + z * z / (Fondo * Fondo) + 0.0001f);
                float dentro = Mathf.Max(0f, raggio - fuori) * Mathf.Clamp01((Alto - h) / 0.08f) * 2000f;      // un centimetro pesa come venti gradi di polso
                return dentro * dentro;
            }
        }

        /// <summary>Spalla e gomito portano il polso sul bersaglio, col gomito in basso e in fuori (a chi è sdraiato sul tavolo ci si appoggia sopra); poi si gira la mano.</summary>
        static void Arto(Transform clavicola, Mossa m, Vector3 polso, Quaternion giro, Vector3 destra, Vector3 su, Vector3 avanti, float sdraiato, float appoggio, in Tronco tronco, float dt)
        {
            Transform[] b = m.b;
            float lato = m.lato;
            // la spalla accompagna il braccio che si alza, se no resta uno spigolo
            Vector3 cade = destra * (lato * 0.25f) - su, sale = polso - b[0].position;
            Gira(clavicola, Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(cade, sale), Spalla));
            Vector3 s = b[0].position, v = polso - s;
            float l1 = (b[1].position - s).magnitude, l2 = (b[2].position - b[1].position).magnitude;
            float d = Mathf.Clamp(v.magnitude, Mathf.Abs(l1 - l2) + 0.02f, (l1 + l2) * 0.995f);
            v.Normalize();
            float x = (l1 * l1 - l2 * l2 + d * d) / (2f * d);
            Vector3 polo = Vector3.ProjectOnPlane(destra * (lato * 0.6f) - su - avanti * 0.35f, v).normalized;
            float raggio = Mathf.Sqrt(Mathf.Max(l1 * l1 - x * x, 0f));
            if (sdraiato > 0f)
            {
                // il gomito gira attorno alla linea spalla-polso: dalla parte di fuori, fino all'altezza del tavolo
                Vector3 sotto = Vector3.ProjectOnPlane(-su, v).normalized, fuori = Vector3.Cross(sotto, v);
                if (Vector3.Dot(fuori, destra) * lato < 0f) fuori = -fuori;
                float c = Mathf.Clamp((s.y + v.y * x - appoggio) / Mathf.Max(raggio * -sotto.y, 0.001f), -1f, 1f);
                polo = Vector3.Slerp(polo, sotto * c + fuori * Mathf.Sqrt(1f - c * c), sdraiato).normalized;
            }
            else
            {
                // dove il polso resterebbe troppo piegato, o il braccio passerebbe nel busto, si alza il gomito in fuori: quanto basta, e senza scatti
                Vector3 dita = giro * m.verso;
                Tronco t = tronco;
                int meglio = 0;
                float meno = float.MaxValue;
                for (int i = -1; i <= Alzate; i++) { float c = Costa(i); if (c < meno) { meno = c; meglio = i; } }
                float prima = Costa(meglio - 1), dopo = Costa(meglio + 1), curva = prima - 2f * meno + dopo;
                float alza = Mathf.Clamp((meglio + (curva > 0.0001f ? Mathf.Clamp(0.5f * (prima - dopo) / curva, -0.5f, 0.5f) : 0f)) * GradiAlzata, -GradiAlzata, Alzate * GradiAlzata);
                // se la mano è partita di corsa e il gomito è rimasto indietro, contro il busto, si sbriga
                float svelto = 7f + 9f * Passo(Entra(Gomito(m.gomitoSu)) / 300f);
                m.gomitoSu = m.viva && dt > 0f ? Insegue(m.gomitoSu, alza, ref m.gomitoVa, svelto, dt) : alza;
                polo = Quaternion.AngleAxis(m.gomitoSu * lato, v) * polo;

                Vector3 Gomito(float gradi) => s + v * x + Quaternion.AngleAxis(gradi * lato, v) * polo * raggio;

                float Entra(Vector3 punta)
                {
                    Vector3 ulna = s + v * d - punta;
                    return t.Entra(Vector3.Lerp(s, punta, 0.55f), 0.044f) + t.Entra(Vector3.Lerp(s, punta, 0.8f), 0.052f) + t.Entra(punta, 0.056f)
                        + t.Entra(punta + ulna * 0.3f, 0.052f) + t.Entra(punta + ulna * 0.65f, 0.042f);
                }

                float Costa(int i)
                {
                    Vector3 punta = Gomito(i * GradiAlzata);
                    float piega = Mathf.Max(0f, Vector3.Angle(s + v * d - punta, dita) - 25f), su2 = i * GradiAlzata * 0.45f;
                    return piega * piega + su2 * su2 + Entra(punta);
                }
            }
            Vector3 gomito = s + v * x + polo * raggio;
            // le ossa hanno la lunghezza su y e la punta del gomito su z: braccio e avambraccio si piegano come una cerniera, senza girarsi fra loro
            Vector3 omero = (gomito - s).normalized, avambraccio = (s + v * d - gomito).normalized;
            b[0].rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(polo, omero), omero);
            b[1].rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(polo, avambraccio), avambraccio);
            // il palmo si gira metà nell'avambraccio e metà nel polso, se no uno dei due si strizza
            Quaternion q = Quaternion.Inverse(b[1].rotation) * giro;
            m.torsione += Mathf.DeltaAngle(m.torsione, 2f * Mathf.Atan2(q.y, q.w) * Mathf.Rad2Deg);      // senza saltare da 180 a -180
            if (Mathf.Abs(m.torsione) > 230f) m.torsione -= Mathf.Sign(m.torsione) * 360f;
            b[1].rotation *= Quaternion.AngleAxis(m.torsione * 0.5f, Vector3.up);
            b[2].rotation = giro;
            m.gomito = gomito;
        }
    }
}
