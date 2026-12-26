using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Come le mani tengono le carte. Ogni presa è fissa rispetto alla carta: dita e polso si calcolano una volta, coi polpastrelli
    /// appoggiati dove si stringe davvero, e poi la mano va dove va la carta. Così le dita non la bucano e non ci scivolano sopra.
    /// Quando una mano cambia bersaglio (dal tavolo a una carta, da una carta al riposo) non si ferma e non salta: continua con la
    /// velocità che aveva e arriva piano su quello nuovo.
    /// </summary>
    public partial class PosaCarte
    {
        public enum Presa
        {
            /// <summary>Una carta o poche, per il bordo: le dita distese da una parte, il pollice dall'altra.</summary>
            Foglio,
            /// <summary>Un mazzo o un mazzetto, dall'alto: il pollice sul bordo vicino, le punte delle dita su quello lontano. Preso per il lungo o per il corto.</summary>
            Lungo, Corto,
            /// <summary>La sinistra: le carte aperte a ventaglio, e il mazzo sul palmo.</summary>
            Ventaglio, Mazzo
        }

        const float MezzoLargo = 0.032f, MezzoAlto = 0.05285f;      // le carte (TavoloCarte.Largo e Alto)

        /// <summary>Una presa: dov'è l'appiglio nello spazio della mano, e le dita strette e aperte. 'arriva' = da che parte ci si avvicina, nello spazio dell'appiglio.</summary>
        class Stretta
        {
            public Vector3 p;
            public Quaternion q;
            public readonly Quaternion[] chiuse = new Quaternion[Braccio], aperte = new Quaternion[Braccio];
            public Vector3 arriva;
            public float gira;                        // di quanto la mano può voltarsi attorno all'appiglio, per andare dietro al braccio
            public Stretta alta;                      // la stessa col polso più dalla parte del dorso della carta: il gomito sta in alto
        }
        readonly Stretta[] m_prese = new Stretta[5];

        /// <summary>Una mano in movimento.</summary>
        class Mossa
        {
            public Transform[] b;
            public float lato, torsione;
            public Transform cosa;                    // quello che tiene, o che va a prendere; null = va al posto fisso, o a riposo
            public Vector3 o, u, n;                   // l'appiglio: il punto, il verso delle dita, la parte del pollice (nello spazio della cosa, se c'è)
            public Stretta presa, prima;
            public float t = 1f, dura = 1f, giro;
            public bool nuova, viva, vicina;
            public Vector3 p, va, gira, p0, v0, r0, w0;
            public Quaternion q;
            public readonly Quaternion[] dita = new Quaternion[Braccio], da = new Quaternion[Braccio];
            public Vector3 via, viaPrima;             // da che parte si arriva, e da che parte si lascia
            public Vector3 scosta;                    // lo stesso per quello che si impugna: ci si va di fianco, non attraverso
            public Vector3 gomito;                    // dov'era un momento fa: la mano si mette nel verso dell'avambraccio
            public Vector3 verso;                     // il verso delle dita, nello spazio dell'osso della mano
            public float alza, alzaVa, volta, voltaVa, gomitoSu, gomitoVa;
            public float sporge;                      // di quanto le dita scendono sotto al polso

            float posata, posataVa;
            /// <summary>Quanto la mano è appoggiata al tavolo. 'altrove' = sta impugnando qualcosa.</summary>
            public float Posata(float altrove, float dt) => posata = Insegue(posata, presa != null ? 0f : Passo(t * 1.6f - 0.6f) * (1f - altrove), ref posataVa, 16f, dt);
        }
        Mossa m_dx, m_sx;

        /// <summary>A che punto è la destra (o la sinistra) verso quello che le si è detto: 1 = c'è.</summary>
        public float Arrivo => m_dx.nuova ? 0f : m_dx.t;
        public bool Tiene => m_dx.presa != null;

        /// <summary>
        /// La destra va a prendere una cosa e poi le resta attaccata, dovunque vada. L'appiglio è nello spazio della cosa: 'o' il punto,
        /// 'u' il verso in cui vanno le dita, 'n' la parte da cui sta il pollice (o, per le prese dall'alto, il sopra).
        /// </summary>
        public void Prende(Transform cosa, Presa presa, Vector3 o, Vector3 u, Vector3 n, float dura) => Cambia(m_dx, cosa, presa, o, u, n, dura);

        /// <summary>La destra lascia quello che ha e torna a posarsi.</summary>
        public void Lascia(float dura) { if (m_dx.presa != null) Cambia(m_dx, dura); }

        /// <summary>La sinistra regge ventaglio o mazzo, in un posto fermo nel mondo.</summary>
        public void Regge(Presa presa, Vector3 o, Vector3 u, Vector3 n, float dura) => Cambia(m_sx, null, presa, o, u, n, dura);
        public void LasciaSinistra(float dura) { if (m_sx.presa != null) Cambia(m_sx, dura); }

        /// <summary>Subito a riposo tutte e due.</summary>
        public void Libera()
        {
            foreach (var m in new[] { m_dx, m_sx }) { m.presa = m.prima = null; m.cosa = null; m.t = 1f; m.nuova = m.viva = false; m.via = m.viaPrima = m.scosta = Vector3.zero; }
        }

        void Cambia(Mossa m, Transform cosa, Presa presa, Vector3 o, Vector3 u, Vector3 n, float dura)
        {
            Cambia(m, dura);
            m.cosa = cosa;
            m.presa = m_prese[(int)presa];
            m.o = o;
            m.u = u;
            m.n = n;
        }

        /// <summary>La destra passa da una cosa all'altra senza posarsi: chi comanda cambia bersaglio di colpo, la mano no.</summary>
        public void Passa(float dura) => Cambia(m_dx, dura);

        static void Cambia(Mossa m, float dura)
        {
            if (!m.nuova) { m.prima = m.presa; m.viaPrima = m.via; }
            m.presa = null;
            m.cosa = null;
            m.dura = Mathf.Max(0.02f, dura);
            m.nuova = true;
        }

        static float Passo(float t) { t = Mathf.Clamp01(t); return t * t * t * (10f + t * (6f * t - 15f)); }

        /// <summary>
        /// Il polso di questo fotogramma. In entrata c'è la meta a riposo; se la mano ha una presa la meta è quella. A ogni cambio la distanza
        /// che resta, e la velocità che si aveva, si consumano insieme in 'dura' secondi.
        /// </summary>
        void Passa(Mossa m, float dt, ref Vector3 polso, ref Quaternion mano)
        {
            Vector3 su = transform.up;
            if (m.presa != null)
            {
                Vector3 o = m.o, u = m.u, n = m.n;
                if (m.cosa != null) { Quaternion c = m.cosa.rotation; o = m.cosa.position + c * o; u = c * u; n = c * n; }
                // attorno al punto dove stringe la mano si volta nel verso dell'avambraccio, e si alza o si abbassa con lui: il polso resta quasi dritto
                bool prende = m.nuova || !m.viva;
                Vector3 braccio = o - (m.viva ? m.gomito : m.b[0].position - su * 0.24f), pollice = Vector3.Cross(n, u) * m.lato;
                float x = Vector3.Dot(braccio, u), y = Vector3.Dot(braccio, pollice), z = Vector3.Dot(braccio, n);
                float volta = Mathf.Clamp(Mathf.Atan2(y, Mathf.Max(x, 0.05f)) * Mathf.Rad2Deg, -m.presa.gira, m.presa.gira);
                float alza = Mathf.Clamp01((Mathf.Atan2(z, new Vector2(x, y).magnitude) * Mathf.Rad2Deg + Bassa) / (Bassa - Alta));
                // a filo del tavolo il polso sta sopra e le dita distese: se no le nocche toccherebbero il legno
                float basso = float.IsNegativeInfinity(Piano) ? 0f : Passo((Piano + 0.17f - o.y) / 0.11f) * Passo(Mathf.Abs(n.y) * 2f);
                alza = Mathf.Lerp(alza, n.y > 0f ? 0f : 1f, basso);
                if (prende) { m.volta = volta; m.alza = alza; m.voltaVa = m.alzaVa = 0f; }
                else { m.volta = Insegue(m.volta, volta, ref m.voltaVa, 12f, dt); m.alza = Insegue(m.alza, alza, ref m.alzaVa, 12f, dt); }
                Quaternion g = Quaternion.LookRotation(Quaternion.AngleAxis(m.volta * m.lato, n) * u, n), dentro = m.presa.q;
                Vector3 punto = m.presa.p;
                if (m.presa.alta != null) { dentro = Quaternion.Slerp(dentro, m.presa.alta.q, m.alza); punto = Vector3.Lerp(punto, m.presa.alta.p, m.alza); }
                mano = g * Quaternion.Inverse(dentro);
                polso = o - mano * punto;
                m.via = g * m.presa.arriva;
            }
            else m.via = m.scosta;
            if (!m.viva) { m.viva = true; m.nuova = false; m.t = 1f; m.p = polso; m.q = mano; m.va = m.gira = Vector3.zero; return; }
            if (m.nuova)
            {
                m.nuova = false;
                m.t = 0f;
                m.p0 = m.p - polso;
                m.vicina = m.p0.magnitude < 0.035f;
                m.v0 = m.va;
                if (m.v0.y < 0f) m.v0.y *= 0.3f;                // non si schianta sul tavolo
                m.r0 = Giri(m.q * Quaternion.Inverse(mano));
                float g = m.r0.magnitude;
                if (g > 2f)
                {
                    // il palmo si rivolta passando col pollice in su, mai all'indietro
                    Assi(m.b, m.lato, out var dita, out var palmo);
                    Vector3 pollice = Quaternion.Inverse(m.b[Mano].rotation) * Vector3.Cross(palmo, dita) * m.lato;
                    if (Vector3.Dot(Giro(m.r0 * 0.5f) * mano * pollice, su) < -0.2f) m.r0 *= 1f - Mathf.PI * 2f / g;
                }
                m.w0 = m.gira;
                for (int i = Indice; i < Braccio; i++) m.da[i] = m.dita[i];
            }
            float prima = m.t;
            m.t = Mathf.Min(1f, m.t + dt / m.dura);
            float s = m.t, resta = 1f - Passo(s), corre = m.dura * s * (1f + s * s * (-6f + s * (8f - 3f * s)));
            float cupola = s * s * (1f - s) * (1f - s) * 16f;
            float largo = Passo((m.p0.magnitude - 0.03f) / 0.06f);        // chi è già lì si risistema e basta: il giro da sopra lo fa chi arriva da lontano
            Vector3 p = polso + m.p0 * resta + m.v0 * corre + (m.via + m.viaPrima) * (cupola * largo)
                + su * (Mathf.Min(0.05f, m.p0.magnitude * 0.14f) * cupola);
            Quaternion q = Giro(m.r0 * resta + m.w0 * corre) * mano;
            // per strada le dita stanno sopra al tavolo: se no arrivando di punta si accartoccerebbero
            float serve = Piano + m.sporge + 0.004f - p.y, bada = Passo(s * 3f) * (1f - Passo(s * 1.4f - 0.4f));
            if (bada > 0f && serve > -0.08f) p += su * (bada * 0.012f * Mathf.Log(1f + Mathf.Exp(serve / 0.012f)));
            if (dt > 0.0001f) { m.va = (p - m.p) / dt; m.gira = Giri(q * Quaternion.Inverse(m.q)) / dt; }
            m.p = polso = p;
            m.q = mano = q;
        }

        void Sporge(Mossa m)
        {
            float basso = 0f;
            for (int d = Indice; d < Braccio; d += 3) basso = Mathf.Max(basso, m.b[Mano].position.y - Polpastrello(m.b, d).y + 0.007f);
            m.sporge = basso;
        }

        /// <summary>Il dito i: aperto mentre la mano va, chiuso quando è arrivata; quando lascia si apre subito.</summary>
        static Quaternion PassaDito(Mossa m, int i, Quaternion riposo, Quaternion aperto)
        {
            Quaternion q;
            float s = m.t;
            if (m.presa != null)
            {
                q = m.presa.alta != null ? Quaternion.Slerp(m.presa.chiuse[i], m.presa.alta.chiuse[i], m.alza) : m.presa.chiuse[i];
                if (m.presa != m.prima || !m.vicina) q = Quaternion.Slerp(Aperto(m, m.presa, i), q, Passo(s * 2.2f - 1.2f));      // chi si sistema solo un po' non molla
            }
            else q = m.prima != null && s < 1f ? Quaternion.Slerp(Aperto(m, m.prima, i), riposo, Passo(s * 1.25f - 0.25f)) : s < 1f ? Quaternion.Slerp(aperto, riposo, Passo(s * 2.2f - 1.2f)) : riposo;
            if (s < 1f) q = Quaternion.Slerp(m.da[i], q, Passo(s * (m.presa == null || m.prima != null ? 3f : 1.7f)));
            return m.dita[i] = q;
        }

        static Quaternion Aperto(Mossa m, Stretta p, int i) => p.alta != null ? Quaternion.Slerp(p.aperte[i], p.alta.aperte[i], m.alza) : p.aperte[i];

        /// <summary>Una rotazione come asse per angolo (radianti), dalla parte più corta; e il contrario.</summary>
        static Vector3 Giri(Quaternion q)
        {
            if (q.w < 0f) q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
            var v = new Vector3(q.x, q.y, q.z);
            float s = v.magnitude;
            return s < 0.00001f ? v * 2f : v * (2f * Mathf.Atan2(s, q.w) / s);
        }

        static Quaternion Giro(Vector3 r)
        {
            float a = r.magnitude;
            return a < 0.00001f ? Quaternion.identity : Quaternion.AngleAxis(a * Mathf.Rad2Deg, r / a);
        }

        // ------------------------------------------------------------------ come si stringe

        const float Bassa = 32f, Alta = -6f;      // di quanto la carta va dentro o fuori dal palmo, in gradi, nei due modi di tenerla per il bordo

        /// <summary>
        /// Le prese, una volta sola. Le misure sono in metri sulla mano dei personaggi (hanno tutti lo stesso scheletro): prima l'appiglio
        /// (dita, palmo, pollice), poi i centri dei polpastrelli visti dall'appiglio (verso le dita, in su dalla parte 'n', verso il pollice).
        /// </summary>
        void FaiPrese()
        {
            const float Dito = 0.0082f, Pollicione = 0.0105f;
            float c, d;
            Vector3 u, n;
            // per il bordo: la carta va dalle radici delle dita alle punte, il pollice la ferma vicino al bordo
            Stretta Foglio(float gradi, Vector3 appiglio)
            {
                c = Mathf.Cos(gradi * Mathf.Deg2Rad); d = Mathf.Sin(gradi * Mathf.Deg2Rad);
                return Stringi(m_destro, 1f, appiglio, new Vector3(c, d, 0f), new Vector3(-d, c, 0f), new Vector3(d, -c, 0f), new Vector3(-0.075f, 0f, 0f), new[]
                {
                    new Vector3(0.060f, -Dito, 0.016f), new Vector3(0.066f, -Dito - 0.001f, -0.008f), new Vector3(0.058f, -Dito, -0.030f), new Vector3(0.040f, -Dito - 0.003f, -0.049f),
                    new Vector3(0.009f, Pollicione, 0.006f)
                }, new Vector3(0f, -0.010f, 0f), new Vector3(-0.004f, 0.018f, 0f));
            }
            var foglio = m_prese[(int)Presa.Foglio] = Foglio(Bassa, new Vector3(0.1030f, 0.0150f, 0.004f));
            foglio.alta = Foglio(Alta, new Vector3(0.0950f, 0.0270f, 0.004f));
            foglio.gira = 50f;
            c = Mathf.Cos(25f * Mathf.Deg2Rad); d = Mathf.Sin(25f * Mathf.Deg2Rad);
            u = new Vector3(c, d, 0f); n = new Vector3(-d, c, 0f);
            m_prese[(int)Presa.Ventaglio] = Stringi(m_sinistro, -1f, new Vector3(0.0886f, 0.0164f, 0.004f), u, n, -n, new Vector3(-0.06f, 0f, 0f), new[]
            {
                new Vector3(0.060f, -Dito, 0.018f), new Vector3(0.066f, -Dito - 0.001f, -0.006f), new Vector3(0.058f, -Dito, -0.028f), new Vector3(0.042f, -Dito - 0.002f, -0.048f),
                new Vector3(0.014f, Pollicione + 0.005f, 0.004f)
            }, new Vector3(0f, -0.010f, 0f), new Vector3(-0.004f, 0.016f, 0f));

            // dall'alto: 'u' è il verso della presa, dal pollice alle dita, 'n' il sopra del mazzo; il centro è sotto al palmo
            c = Mathf.Cos(20f * Mathf.Deg2Rad); d = Mathf.Sin(20f * Mathf.Deg2Rad);
            u = new Vector3(c, -d, 0f); n = new Vector3(-d, -c, 0f);
            for (int i = 0; i < 2; i++)
            {
                float mezzo = i == 0 ? MezzoAlto : MezzoLargo, avanti = i == 0 ? 0.050f : 0.034f;
                Vector3 nocche = new Vector3(0.094f, 0.004f, 0f);
                m_prese[(int)Presa.Lungo + i] = Stringi(m_destro, 1f, nocche + u * (avanti - mezzo) - n * 0.049f, u, n, u, new Vector3(0f, 0.05f, 0f), new[]
                {
                    new Vector3(mezzo + 0.0075f, 0.0085f, 0.019f), new Vector3(mezzo + 0.0085f, 0.0090f, -0.004f), new Vector3(mezzo + 0.0075f, 0.0085f, -0.025f), new Vector3(mezzo - 0.004f, 0.016f, -0.046f),
                    new Vector3(-mezzo - 0.0095f, 0.0105f, 0.014f)
                }, new Vector3(0.016f, 0.008f, 0f), new Vector3(-0.014f, 0.006f, 0f));
                m_prese[(int)Presa.Lungo + i].gira = 14f;
            }

            // il mazzo sul palmo: 'u' è il verso della larghezza, 'n' il sopra; il pollice lungo un fianco, le dita girate attorno all'altro
            c = Mathf.Cos(25f * Mathf.Deg2Rad); d = Mathf.Sin(25f * Mathf.Deg2Rad);
            m_prese[(int)Presa.Mazzo] = Stringi(m_sinistro, -1f, new Vector3(0.092f, 0.019f, 0f), new Vector3(c, 0f, -d), Vector3.up, new Vector3(c, 0f, -d), new Vector3(0f, -0.04f, 0f), new[]
            {
                new Vector3(MezzoLargo + 0.0080f, 0.013f, 0.036f), new Vector3(MezzoLargo + 0.0088f, 0.013f, 0.014f), new Vector3(MezzoLargo + 0.0080f, 0.012f, -0.008f), new Vector3(MezzoLargo + 0.0075f, 0.010f, -0.028f),
                new Vector3(-MezzoLargo - 0.0095f, 0.015f, 0.046f)
            }, new Vector3(0.014f, 0.004f, 0f), new Vector3(-0.012f, 0.006f, 0f));
        }

        /// <summary>
        /// Una presa dai polpastrelli. 'o', 'u', 'n' nello spazio della mano (x = verso le dita, y = fuori dal palmo, z = verso il pollice);
        /// 'preme' = da che parte spinge il pollice, lo stesso spazio; 'apreDita' e 'aprePollice' = di quanto si scostano quando si apre.
        /// </summary>
        Stretta Stringi(Transform[] b, float lato, Vector3 o, Vector3 u, Vector3 n, Vector3 preme, Vector3 arriva, Vector3[] punti, Vector3 apreDita, Vector3 aprePollice)
        {
            Base();
            Assi(b, lato, out var dita, out var palmo);
            Vector3 fuori = Vector3.Cross(palmo, dita) * lato, polso = b[Mano].position;
            Vector3 Mondo(Vector3 a) => dita * a.x + palmo * a.y + fuori * a.z;
            Vector3 um = Mondo(u), nm = Mondo(n), vm = Vector3.Cross(nm, um) * lato, om = polso + Mondo(o);
            if (Vector3.Dot(vm, fuori) < 0f) vm = -vm;      // la terza misura è sempre verso il pollice
            Quaternion libera = Quaternion.Inverse(b[Mano].rotation);
            var s = new Stretta { p = libera * (om - polso), q = libera * Quaternion.LookRotation(um, nm), arriva = new Vector3(0f, arriva.y, arriva.x) };
            for (int giro = 0; giro < 2; giro++)
            {
                Base();
                for (int k = 0; k < 5; k++)
                {
                    Vector3 a = punti[k];
                    if (giro == 1) a += k == 4 ? aprePollice : apreDita;
                    Vector3 bersaglio = om + um * a.x + nm * a.y + vm * a.z;
                    int d = Indice + k * 3;
                    Vector3 dritto = (b[d + 1].position - b[d].position).normalized;
                    // il pollice si piega verso il palmo, di traverso alle altre dita; quando preme si gira col polpastrello su quello che tocca
                    Vector3 era = k == 4 ? Vector3.Cross(dritto, palmo * 0.35f - fuori * 0.94f) : Vector3.Cross(dita, palmo);
                    Vector3 va = (bersaglio - b[d].position).normalized;
                    Vector3 cerniera = k == 4 ? Vector3.Cross(va, Vector3.ProjectOnPlane(Mondo(preme), va).normalized * 0.65f + Vector3.ProjectOnPlane(palmo * 0.35f - fuori * 0.94f, va).normalized * 0.35f) : era;
                    Arriva(b, d, bersaglio, dritto, era, cerniera);
                }
                var segna = giro == 0 ? s.chiuse : s.aperte;
                for (int i = Indice; i < Braccio; i++) segna[i] = b[i].localRotation;
            }
            return s;
        }

        /// <summary>Un dito di tre ossa mette il polpastrello su un punto: le due nocche si piegano insieme quanto serve, la prima lo punta.</summary>
        static void Arriva(Transform[] b, int d, Vector3 bersaglio, Vector3 dritto, Vector3 era, Vector3 cerniera)
        {
            const float Punta = 0.018f, Ultima = 0.6f;
            // disteso
            Gira(b[d + 1], Quaternion.FromToRotation(b[d + 2].position - b[d + 1].position, dritto));
            Gira(b[d + 2], Quaternion.FromToRotation(b[d + 2].rotation * b[d + 2].localPosition.normalized, dritto));
            float l0 = (b[d + 1].position - b[d].position).magnitude, l1 = (b[d + 2].position - b[d + 1].position).magnitude;
            Vector3 v = bersaglio - b[d].position;
            float lungo = v.magnitude, da = 3f, a = 115f, x = 0f, y = 0f;
            for (int i = 0; i < 18; i++)
            {
                float g = (da + a) * 0.5f, r = g * Mathf.Deg2Rad;
                x = l0 + l1 * Mathf.Cos(r) + Punta * Mathf.Cos(r * (1f + Ultima));
                y = l1 * Mathf.Sin(r) + Punta * Mathf.Sin(r * (1f + Ultima));
                if (x * x + y * y > lungo * lungo) da = g; else a = g;
            }
            v /= lungo;
            Vector3 asse = Vector3.ProjectOnPlane(cerniera, v).normalized;
            Vector3 primo = Quaternion.AngleAxis(-Mathf.Atan2(y, x) * Mathf.Rad2Deg, asse) * v;
            Gira(b[d], Quaternion.LookRotation(primo, asse) * Quaternion.Inverse(Quaternion.LookRotation(dritto, era)));
            Gira(b[d + 1], Quaternion.AngleAxis(da, asse));
            Gira(b[d + 2], Quaternion.AngleAxis(da * Ultima, asse));
        }
    }
}
