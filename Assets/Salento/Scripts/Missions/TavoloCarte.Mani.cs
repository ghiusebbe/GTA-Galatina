using System;
using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le mani di chi gioca a carte, uguali per tutti i tavoli: nessuna carta si muove da sola. Chi fa il mazzo lo prende nella sinistra, lo
    /// mescola e dà le carte con la destra, che le porta e poi le lascia scivolare finché il tavolo le frena; chi le riceve le
    /// raccoglie per il bordo e le apre a ventaglio; chi cala sfila una carta, la gira e la lascia cadere al suo posto. La mano sta attaccata
    /// alla carta che tiene (PosaCarte.Prese.cs): qui si muovono le carte, lungo linee senza spigoli. Qui c'è anche la bocca di chi parla.
    /// I posti a sedere sono numerati, 0 = chi gioca.
    /// </summary>
    public abstract partial class TavoloCarte
    {
        /// <summary>Chi sta al posto k, e da che parte del tavolo.</summary>
        protected abstract PosaCarte Mano(int k);
        protected abstract Quaternion Lato(int k);
        /// <summary>La carta i di n nel ventaglio di k. 'alza' = quella che si sta scegliendo; 'apre' = da 0, tutte pari in un mazzetto, a 1.</summary>
        protected abstract Posto InMano(int k, int i, int n, float alza, float apre = 1f);
        /// <summary>Il ventaglio di k, visto dal suo posto: il punto dove si stringono le carte, il loro verso in su e la faccia.</summary>
        protected abstract void Ventaglio(int k, out Vector3 dove, out Vector3 su, out Vector3 faccia);
        /// <summary>Dove sta il mazzo nella sinistra di chi dà le carte, visto dal suo posto.</summary>
        protected abstract Vector3 Pugno { get; }

        protected const float Riposa = 0.36f;                 // la mano che va o torna

        /// <summary>Quanto si va piano a questo tavolo: 1,5 = ogni gesto dura una volta e mezza.</summary>
        protected virtual float Calma => 1f;
        /// <summary>Più di 1 quando chi gioca ha fretta e salta avanti (mentre si danno le carte).</summary>
        protected float m_fretta = 1f;
        protected float Dt => Time.deltaTime * m_fretta / Calma;
        protected IEnumerator Pausa(float s) { for (float t = 0f; t < s; t += Dt) yield return null; }

        // ogni mano fa una cosa alla volta: chi comincia un movimento prende il numero, e quello di prima si ferma
        protected readonly int[] m_destra = new int[4];

        Vector3 Verso(int k, float destra, float avanti) => m_radice.rotation * (Lato(k) * new Vector3(destra, 0f, avanti));
        protected float Durata(float s) => s * Calma / m_fretta;

        /// <summary>
        /// La destra di k va a prendere una carta per il bordo che ha dalla sua parte: pollice sulla figura, dita sul dorso. 'lungo' = quanto
        /// più in là del mezzo, dalla parte del pollice. 'bordo' = 1 o -1 per dire quale dei due lati lunghi, 0 = quello che le capita a destra.
        /// </summary>
        protected void Pinza(int k, Transform carta, float lungo, float dura, float bordo = 0f)
        {
            m_destra[k]++;
            float e = bordo != 0f ? bordo : Vector3.Dot(carta.right, Verso(k, 1f, -0.15f)) >= 0f ? 1f : -1f;
            Mano(k).Prende(carta, PosaCarte.Presa.Foglio, new Vector3(e * Largo * 0.5f, -e * lungo, 0f), Vector3.right * -e, Vector3.forward, Durata(dura));
        }

        /// <summary>La destra di k va a prendere dall'alto un mazzo o un mazzetto, per il lungo o per il corto secondo come sta. 'sotto' = quanto è più in basso il fondo.</summary>
        protected void Artiglia(int k, Transform mazzo, float dura, float sotto = 0f)
        {
            m_destra[k]++;
            Vector3 avanti = Verso(k, -0.45f, 0.9f), sopra = mazzo.forward.y > 0f ? Vector3.forward : Vector3.back;
            float x = Vector3.Dot(mazzo.right, avanti), y = Vector3.Dot(mazzo.up, avanti);
            bool lungo = Mathf.Abs(y) >= Mathf.Abs(x) * 0.8f;
            Mano(k).Prende(mazzo, lungo ? PosaCarte.Presa.Lungo : PosaCarte.Presa.Corto, sopra * -sotto, lungo ? Vector3.up * Mathf.Sign(y) : Vector3.right * Mathf.Sign(x), sopra, Durata(dura));
        }

        /// <summary>Aspetta che la destra di k sia arrivata (quasi: il gesto dopo comincia mentre finisce questo).</summary>
        protected IEnumerator Attende(int k, float quanto = 0.86f)
        {
            var p = Mano(k);
            while (p != null && p.Arrivo < quanto) yield return null;
        }

        /// <summary>La destra torna a posarsi: lascia la carta, o quello che impugna.</summary>
        protected void Ritira(int k)
        {
            var p = Mano(k);
            m_destra[k]++;
            if (p.Tende > 0f) p.Passa(Durata(Riposa * 1.5f)); else p.Lascia(Durata(Riposa * 1.25f));
            p.Tende = p.Impugna = 0f;
        }

        protected void Ventaglio(int k, float dura)
        {
            Ventaglio(k, out var dove, out var su, out var faccia);
            Vector3 traverso = Vector3.Cross(faccia, su).normalized;      // la destra di chi guarda le carte
            if (traverso.x < 0f) traverso = -traverso;
            Quaternion q = m_radice.rotation * Lato(k);
            Mano(k).Regge(PosaCarte.Presa.Ventaglio, m_radice.position + q * (dove - su * 0.0085f), q * (traverso * 0.66f + su * 0.75f).normalized, q * faccia, Durata(dura));
        }

        // ------------------------------------------------------------------ carte in mano che si spostano

        /// <summary>
        /// Un mazzetto (o una carta sola) in mano a qualcuno, che passa per certi posti senza mai fermarsi né fare spigoli. La carta 'guida' è quella
        /// che la mano stringe; le altre le stanno attorno, e intanto si mettono pari. 'spinta' = con quanta velocità arriva in fondo, 0 = si ferma.
        /// </summary>
        class Viaggio
        {
            public Transform[] cose;
            public int guida;
            public Posto[] da, a, via;
            public float[] quando;
            public float t, dura, spinta;
        }
        readonly List<Viaggio> m_viaggi = new List<Viaggio>();

        protected static Posto Qui(Transform t) => new Posto(t.localPosition, t.localRotation);

        /// <summary>'passo' = quanto sta ogni carta davanti a quella prima, dalla parte della figura, quando sono pari.</summary>
        protected object Sposta(Transform[] cose, int guida, float passo, float dura, float spinta, params Posto[] via)
        {
            Transform g = cose[guida];
            Quaternion giro = Quaternion.Inverse(g.localRotation);
            var v = new Viaggio { cose = cose, guida = guida, dura = Mathf.Max(0.02f, dura * Calma), spinta = spinta, da = new Posto[cose.Length], a = new Posto[cose.Length], via = new Posto[via.Length + 1], quando = new float[via.Length + 1] };
            for (int i = 0; i < cose.Length; i++)
            {
                v.da[i] = new Posto(giro * (cose[i].localPosition - g.localPosition), giro * cose[i].localRotation);
                // quelle capovolte, o girate, restano com'erano: conta solo che siano pari
                Vector3 su = v.da[i].q * Vector3.up, faccia = v.da[i].q * Vector3.forward;
                v.a[i] = new Posto(new Vector3(0f, 0f, (i - guida) * passo), Quaternion.LookRotation(faccia.z < 0f ? Vector3.back : Vector3.forward, su.y < 0f ? Vector3.down : Vector3.up));
                for (int j = m_voli.Count - 1; j >= 0; j--) if (m_voli[j].cosa == cose[i]) m_voli.RemoveAt(j);
                for (int j = m_viaggi.Count - 1; j >= 0; j--) if (System.Array.IndexOf(m_viaggi[j].cose, cose[i]) >= 0) m_viaggi.RemoveAt(j);
            }
            v.via[0] = Qui(g);
            for (int i = 0; i < via.Length; i++)
            {
                Posto prima = v.via[i], poi = via[i];
                float gira = Quaternion.Dot(prima.q, poi.q);
                if (gira < 0f) poi.q = new Quaternion(-poi.q.x, -poi.q.y, -poi.q.z, -poi.q.w);
                v.via[i + 1] = poi;
                v.quando[i + 1] = v.quando[i] + Mathf.Max(0.004f, (poi.p - prima.p).magnitude + 0.11f * 2f * Mathf.Acos(Mathf.Clamp(Mathf.Abs(gira), 0f, 1f)));
            }
            for (int i = 1; i <= via.Length; i++) v.quando[i] /= v.quando[via.Length];
            m_viaggi.Add(v);
            return v;
        }

        bool Volano(Transform[] cose)
        {
            foreach (var v in m_voli) if (System.Array.IndexOf(cose, v.cosa) >= 0) return true;
            return false;
        }

        /// <summary>A che punto è un viaggio: 1 = arrivato (o interrotto da un altro).</summary>
        protected float Strada(object viaggio) => m_viaggi.Contains((Viaggio)viaggio) ? ((Viaggio)viaggio).t : 1f;
        protected IEnumerator Fino(object viaggio, float quanto = 1f) { while (Strada(viaggio) < quanto) yield return null; }

        void MuoviViaggi(float dt)
        {
            for (int i = m_viaggi.Count - 1; i >= 0; i--)
            {
                var v = m_viaggi[i];
                v.t = Mathf.Min(1f, v.t + dt * m_fretta / v.dura);
                float t = v.t, k = v.spinta > 0f ? t * t * (3f - v.spinta + (v.spinta - 2f) * t) : t * t * t * (10f + t * (6f * t - 15f));
                Posto g = Curva(v.via, v.quando, k);
                float pari = Dolce(Mathf.Clamp01(t * 2.2f));
                for (int c = 0; c < v.cose.Length; c++)
                {
                    Posto r = new Posto(Vector3.Lerp(v.da[c].p, v.a[c].p, pari), Quaternion.Slerp(v.da[c].q, v.a[c].q, pari));
                    Metti(v.cose[c], new Posto(g.p + g.q * r.p, g.q * r.q));
                }
                if (v.t >= 1f) m_viaggi.RemoveAt(i);
            }
        }

        /// <summary>Un punto della linea che passa per tutti i posti, liscia anche dove li tocca.</summary>
        static Posto Curva(Posto[] via, float[] quando, float k)
        {
            int n = via.Length - 1, i = 0;
            while (i < n - 1 && k > quando[i + 1]) i++;
            float h = quando[i + 1] - quando[i], s = (k - quando[i]) / h, s2 = s * s, s3 = s2 * s;
            float a = 2f * s3 - 3f * s2 + 1f, b = (s3 - 2f * s2 + s) * h, c = 1f - a, d = (s3 - s2) * h;
            Vector3 p = via[i].p * a + Pende(via, quando, i, out Vector4 q0) * b + via[i + 1].p * c + Pende(via, quando, i + 1, out Vector4 q1) * d;
            Vector4 q = Quattro(via[i].q) * a + q0 * b + Quattro(via[i + 1].q) * c + q1 * d;
            return new Posto(p, new Quaternion(q.x, q.y, q.z, q.w).normalized);
        }

        static Vector4 Quattro(Quaternion q) => new Vector4(q.x, q.y, q.z, q.w);

        static Vector3 Pende(Posto[] via, float[] quando, int i, out Vector4 q)
        {
            int n = via.Length - 1, da = Mathf.Max(0, i - 1), a = Mathf.Min(n, i + 1);
            if (i == 0 || i == n) { q = (Quattro(via[a].q) - Quattro(via[da].q)) * (1f / (quando[a] - quando[da])); return (via[a].p - via[da].p) / (quando[a] - quando[da]); }
            float h0 = quando[i] - quando[da], h1 = quando[a] - quando[i], w0 = h1 / (h0 + h1), w1 = h0 / (h0 + h1);
            q = (Quattro(via[i].q) - Quattro(via[da].q)) * (w0 / h0) + (Quattro(via[a].q) - Quattro(via[i].q)) * (w1 / h1);
            return (via[i].p - via[da].p) * (w0 / h0) + (via[a].p - via[i].p) * (w1 / h1);
        }

        /// <summary>
        /// La carta che finisce in 'a', un attimo prima di toccare il tavolo: alzata dalla parte della mano, che ha le dita (o il pollice)
        /// lì sotto. Vale anche per quando la si raccoglie. 'bordo' = il lato lungo che la mano stringe.
        /// </summary>
        protected static Posto Sollevata(Posto a, float bordo)
        {
            bool scoperta = (a.q * Vector3.forward).y > 0f;
            Vector3 u = a.q * Vector3.right * -bordo, perno = a.p + u * (Largo * 0.5f);
            Quaternion alza = Quaternion.AngleAxis(scoperta ? 20f : 22f, Vector3.Cross(-u, Vector3.up));
            return new Posto(perno + alza * (a.p - perno) + Vector3.up * (scoperta ? 0.017f : 0.004f), alza * a.q);
        }

        /// <summary>Quale lato lungo della carta sta più a destra di k (o più vicino a lui).</summary>
        protected float Bordo(int k, Quaternion q, float vicino = 0.15f) => Vector3.Dot(q * Vector3.right, Lato(k) * new Vector3(1f, 0f, -vicino)) >= 0f ? 1f : -1f;

        /// <summary>Lo stesso posto con la figura capovolta: da dietro le carte sono uguali.</summary>
        protected static Posto Capovolta(Posto a) => new Posto(a.p, a.q * new Quaternion(0f, 0f, 1f, 0f));

        /// <summary>A metà strada fra due posti, in aria. Una carta che si gira mostra la figura a chi la gira, non agli altri.</summary>
        protected Posto InAria(int k, Posto da, Posto a, float alto, float dove = 0.5f)
        {
            Quaternion d = a.q * Quaternion.Inverse(da.q);
            if (d.w < 0f) d = new Quaternion(-d.x, -d.y, -d.z, -d.w);
            Quaternion mezza = new Quaternion(d.x, d.y, d.z, d.w + 1f).normalized * da.q;
            if (d.w < 0.6f && Vector3.Dot(mezza * Vector3.forward, Lato(k) * new Vector3(0f, 0.3f, -1f)) < 0f) mezza = new Quaternion(-d.x, -d.y, -d.z, 1f - d.w).normalized * da.q;
            else if (d.w >= 0.6f) mezza = Quaternion.Slerp(da.q, a.q, dove);
            Vector3 p = Vector3.Lerp(da.p, a.p, dove);
            p.y = Mathf.Max(da.p.y, a.p.y) + alto;
            return new Posto(p, mezza);
        }

        // ------------------------------------------------------------------ il mazzo

        protected Transform m_mazzo, m_mezzo;       // il mazzo, e la parte che la destra ha in mano quando mescola
        protected int m_nelMazzo;

        protected static void Pila(Transform t, int quante)
        {
            t.gameObject.SetActive(quante > 0);
            t.localScale = new Vector3(1f, 1f, Mathf.Max(1, quante) * Spesso);
        }

        protected void Mazzo(int quante) { m_nelMazzo = quante; Pila(m_mazzo, quante); }

        /// <summary>Il mazzo sul tavolo, davanti a k.</summary>
        protected Posto Mucchio(int k, float x, float z) => Gira(k, Piatta(x, z, 0f, 0.0005f));

        Posto Gira(int k, Posto a) => new Posto(Lato(k) * a.p, Lato(k) * a.q);

        static readonly Vector3 s_sopra = new Vector3(0.10f, 0.92f, -0.30f).normalized;      // da che parte guarda il mazzo in mano: in su, un po' verso di lui

        /// <summary>Il mazzo in mano a k. Per mescolare sta di traverso, che la destra ci arriva dritta; per dare le carte si raddrizza.</summary>
        Posto InPugno(int k, bool mescola) => Gira(k, new Posto(Pugno, Quaternion.LookRotation(s_sopra, Vector3.ProjectOnPlane(new Vector3(mescola ? -0.9f : 0.1f, 0f, 1f), s_sopra).normalized)));

        /// <summary>La cima di una pila: lì si prende, e lì si posa.</summary>
        static Posto Cima(Transform pila) => new Posto(pila.localPosition + pila.localRotation * Vector3.forward * pila.localScale.z, pila.localRotation);

        /// <summary>La prima carta di una pila, coperta com'è.</summary>
        protected static Posto Coperta(Transform pila)
        {
            Posto a = Cima(pila);
            return new Posto(a.p, Quaternion.LookRotation(a.q * Vector3.back, a.q * Vector3.up));
        }

        /// <summary>La sinistra di k col mazzo sul palmo.</summary>
        void TieneIlMazzo(int k, Posto a, float dura)
        {
            Quaternion q = m_radice.rotation * a.q;
            Vector3 fianco = q * Vector3.right;
            if (Vector3.Dot(fianco, Verso(k, 1f, 0f)) < 0f) fianco = -fianco;
            Mano(k).Regge(PosaCarte.Presa.Mazzo, Mondo(a.p), fianco, q * Vector3.forward, Durata(dura));
        }

        /// <summary>Chi dà le carte prende il mazzo dal tavolo e lo mescola come si fa qui: la destra lo tiene e ne lascia cadere un po' alla volta nella sinistra.</summary>
        protected IEnumerator PrendeEMescola(int k)
        {
            Artiglia(k, m_mazzo, Mano(k).Tiene ? 0.15f : Riposa);
            yield return Attende(k);
            Posto pugno = InPugno(k, true);
            TieneIlMazzo(k, pugno, 0.6f);
            SalentoAudio.PlayUi("sfiora");
            yield return Fino(Sposta(new[] { m_mazzo }, 0, 0f, 0.7f, 0f, InAria(k, Qui(m_mazzo), pugno, 0.035f, 0.6f), pugno));
            int tutte = m_nelMazzo, colpi = 5;
            for (int giro = 0; giro < 2; giro++)
            {
                // la destra se lo riprende tutto, lasciandone qualcuna sotto
                int sotto = Mathf.Min(tutte - 1, 4 + giro * 2), alto = tutte - sotto;
                Mazzo(sotto);
                Pila(m_mezzo, alto);
                Metti(m_mezzo, Cima(m_mazzo));
                SalentoAudio.PlayUi("mazzo");
                for (int c = 0; c < colpi; c++)
                {
                    Artiglia(k, m_mezzo, 0.2f);      // ogni volta ne ha meno: si risistema
                    // su, e giù di nuovo: la cima della sinistra cresce, quello che resta nella destra cala
                    float largo = 0.036f + 0.010f * Mathf.Sin(c * 2.1f + giro);
                    for (float t = 0f; t < 1f; t += Dt / 0.27f)
                    {
                        Posto cima = Cima(m_mazzo);
                        float su = (1f - Mathf.Cos(t * Mathf.PI * 2f)) * 0.5f;
                        Metti(m_mezzo, new Posto(cima.p + cima.q * new Vector3(0f, -0.006f * su, 0.0012f + largo * su), cima.q * Quaternion.Euler(-7f * su, 0f, 0f)));
                        yield return null;
                    }
                    int cade = c == colpi - 1 ? alto : Mathf.Min(alto - 1, tutte / (colpi + 1) + UnityEngine.Random.Range(-2, 3));
                    alto -= cade;
                    Mazzo(m_nelMazzo + cade);
                    Pila(m_mezzo, alto);
                }
            }
            Pila(m_mezzo, 0);
            Mazzo(tutte);
            // la sinistra lo raddrizza da sola, con la destra pronta lì sopra
            Posto alta = Cima(m_mazzo);
            Sposta(new[] { m_mezzo }, 0, 0f, 0.4f, 0f, new Posto(alta.p + new Vector3(0f, 0.04f, 0f), alta.q));
            pugno = InPugno(k, false);
            TieneIlMazzo(k, pugno, 0.45f);
            yield return Fino(Sposta(new[] { m_mazzo }, 0, 0f, 0.45f, 0f, pugno), 0.9f);
        }

        /// <summary>Il mazzo passa dalla sinistra al tavolo, portato dalla destra.</summary>
        protected IEnumerator PosaIlMazzo(int k, Posto dove)
        {
            Artiglia(k, m_mazzo, 0.32f);
            yield return Attende(k);
            Mano(k).LasciaSinistra(Durata(0.6f));
            yield return Fino(Sposta(new[] { m_mazzo }, 0, 0f, 0.62f, 0f, InAria(k, Qui(m_mazzo), dove, 0.03f), dove));
            SalentoAudio.PlayUi("cala");
        }

        // ------------------------------------------------------------------ dare, raccogliere, calare

        /// <summary>
        /// Chi dà le carte ne prende un mazzetto da sopra e lo manda ad 'arrivo'. 'lascia' è dove la mano lo lascia andare, dal suo posto: se
        /// l'arrivo è più in là il mazzetto ci scivola da solo.
        /// </summary>
        protected IEnumerator Dai(int k, List<int> carte, int prima, int quante, Vector3 lascia, Posto arrivo)
        {
            Mazzo(m_nelMazzo - quante);
            Posto cima = Coperta(m_mazzo);
            // il rovescio è uguale da tutte e due le parti: la carta esce girata come le conviene per arrivare
            if (Vector3.Dot(arrivo.q * Vector3.up, cima.q * Vector3.up) < 0f) cima = Capovolta(cima);
            var cose = new Transform[quante];
            for (int i = 0; i < quante; i++)
            {
                cose[i] = m_carte[carte[prima + i]];
                Metti(cose[i], new Posto(cima.p + cima.q * Vector3.back * (i * Spesso), cima.q));
                cose[i].gameObject.SetActive(true);
            }
            Pinza(k, cose[0], -0.012f, 0.34f);
            float bordo = Bordo(k, cima.q);
            yield return Attende(k);
            SalentoAudio.PlayUi("sfiora");
            // esce di lato dalla mano sinistra, che ha le dita sul bordo
            Posto esce = new Posto(cima.p + Lato(k) * new Vector3(0.035f, 0.032f, 0.02f), Quaternion.Slerp(cima.q, arrivo.q, 0.15f));
            Vector3 via = Lato(k) * lascia;
            via.y = arrivo.p.y;
            Vector3 corsa = arrivo.p - via;
            float resta = corsa.magnitude;
            if (resta < 0.03f)
            {
                yield return Cade(k, cose, 0, -Spesso, 0.5f, arrivo, bordo, false, esce);
                yield break;
            }
            Quaternion piatta = Quaternion.LookRotation(Vector3.down, Vector3.ProjectOnPlane(cima.q * Vector3.up, Vector3.up));
            Posto parte = Sollevata(new Posto(via, Quaternion.Slerp(piatta, arrivo.q, 0.5f)), bordo);
            yield return Fino(Sposta(cose, 0, -Spesso, 0.5f, 1.5f, esce, new Posto(Vector3.Lerp(esce.p, parte.p, 0.55f) + Vector3.up * 0.02f, Quaternion.Slerp(esce.q, parte.q, 0.6f)), parte));
            Scivola(k, cose, arrivo, 0.0035f, Vector3.Distance(esce.p, parte.p) * 1.5f / 0.5f);
        }

        /// <summary>La destra apre le dita e il mazzetto va avanti da solo, sempre più piano: chi sta sopra scappa un po' di più.</summary>
        protected void Scivola(int k, Transform[] cose, Posto arrivo, float sparge, float corre)
        {
            Vector3 corsa = arrivo.p - cose[0].localPosition;
            corsa.y = 0f;
            float dura = Mathf.Clamp(2f * corsa.magnitude / Mathf.Max(0.2f, corre), 0.22f, 0.6f), storta = UnityEngine.Random.Range(-1.4f, 1.4f);
            Vector3 verso = corsa.normalized;
            for (int i = 0; i < cose.Length; i++)
                Vola(cose[i], new Posto(arrivo.p + verso * (i * sparge) + Vector3.up * (i * Spesso), Quaternion.AngleAxis(i * storta, Vector3.up) * arrivo.q), dura, 0f, null, Moto.Frena);
            SalentoAudio.PlayUi("carta");
            Ritira(k);
        }

        /// <summary>Tira su il bordo di quello che sta sul tavolo mentre la mano ci arriva: le dita ci vanno sotto, non attraverso.</summary>
        protected IEnumerator Solleva(int k, Transform[] cose, int guida, float passo, float bordo)
        {
            yield return Attende(k, 0.45f);
            SalentoAudio.PlayUi("sfiora");
            yield return Fino(Sposta(cose, guida, passo, 0.26f, 0f, Sollevata(Qui(cose[guida]), bordo)), 0.95f);
        }

        /// <summary>La mano porta un mazzetto sopra al suo posto, alzato dalla sua parte; poi lo lascia, e quello cade piatto.</summary>
        protected IEnumerator Cade(int k, Transform[] cose, int guida, float passo, float dura, Posto arrivo, float bordo, bool resta, params Posto[] via)
        {
            var tutti = new Posto[via.Length + 1];
            via.CopyTo(tutti, 0);
            tutti[via.Length] = Sollevata(arrivo, bordo);
            yield return Fino(Sposta(cose, guida, passo, dura, 0f, tutti), 0.97f);
            Vector3 su = arrivo.q * Vector3.forward * passo;
            for (int i = 0; i < cose.Length; i++)
            {
                Quaternion q = Quaternion.Inverse(cose[guida].localRotation) * cose[i].localRotation;
                Vola(cose[i], new Posto(arrivo.p + su * (i - guida), arrivo.q * q), 0.1f, 0f, i > 0 ? (System.Action)null : () => SalentoAudio.PlayUi("cala"), Moto.Parte);
            }
            if (!resta) Ritira(k);
        }

        readonly List<Posto> m_pila = new List<Posto>(10);

        /// <summary>Chi ha ricevuto le carte ne alza il bordo, le gira verso di sé, le passa nella sinistra e le apre a ventaglio.</summary>
        protected IEnumerator Apre(int k, List<int> mano)
        {
            int n = mano.Count;
            var cose = new Transform[n];
            for (int i = 0; i < n; i++) cose[i] = m_carte[mano[i]];
            while (Volano(cose)) yield return null;      // si aspetta che si fermino
            m_pila.Clear();
            for (int i = 0; i < n; i++) m_pila.Add(Qui(cose[i]));
            // sul tavolo sono coperte e tutte uguali: chi le raccoglie le trova già nell'ordine giusto
            m_pila.Sort((a, b) => b.p.y.CompareTo(a.p.y));
            for (int i = 0; i < n; i++) Metti(cose[i], m_pila[i]);
            Transform ultima = cose[n - 1];
            Mano(k).Guarda = Mondo(InMano(k, n / 2, n, 0f).p);
            Pinza(k, ultima, 0.016f, Riposa * 1.1f);
            float bordo = Bordo(k, ultima.localRotation);
            yield return Attende(k, 0.45f);
            SalentoAudio.PlayUi("sfiora");
            Posto su = Qui(ultima);
            yield return Fino(Sposta(cose, n - 1, Spesso, 0.22f, 0f, Sollevata(new Posto(su.p, Quaternion.LookRotation(Vector3.down, Vector3.ProjectOnPlane(su.q * Vector3.up, Vector3.up))), bordo)), 0.95f);
            Ventaglio(k, 0.62f);
            Posto chiuse = InMano(k, n - 1, n, 0f, 0f);
            yield return Fino(Sposta(cose, n - 1, (InMano(k, 1, 2, 0f, 0f).p - InMano(k, 0, 2, 0f, 0f).p).magnitude, 0.72f, 0f, InAria(k, Qui(ultima), chiuse, 0.012f, 0.55f), chiuse));
            SalentoAudio.PlayUi("carta");
            Pinza(k, cose[0], 0.022f, 0.22f);      // la destra tira la prima, e le altre si aprono dietro
            for (float t = 0f; t < 1f; t += Dt / 0.62f)
            {
                for (int i = 0; i < n; i++) Metti(cose[i], InMano(k, i, n, 0f, Dolce(t)));
                yield return null;
            }
            for (int i = 0; i < n; i++) Metti(cose[i], InMano(k, i, n, 0f));
            Ritira(k);
        }

        /// <summary>
        /// Una carta dal ventaglio al tavolo, tutto in un gesto: la destra la sfila verso l'alto, la gira e la lascia cadere al suo posto.
        /// 'sfilata' = è uscita, il ventaglio si stringe. 'resta' = la mano non torna a posarsi, ne prende subito un'altra.
        /// </summary>
        protected IEnumerator Cala(int k, Transform carta, Posto a, Action sfilata, bool resta = false)
        {
            Pinza(k, carta, 0.026f, Riposa);
            float bordo = Bordo(k, carta.localRotation);
            yield return Attende(k);
            Posto qui = Qui(carta), fuori = new Posto(qui.p + qui.q * new Vector3(0f, 0.075f, 0.012f), qui.q), sopra = InAria(k, fuori, Sollevata(a, bordo), 0.012f, 0.55f);
            var cose = new[] { carta };
            var cade = Cade(k, cose, 0, 0f, 0.62f, a, bordo, resta, fuori, sopra);
            StartCoroutine(cade);
            yield return Pausa(0.62f * 0.36f);
            sfilata();
            yield return Pausa(0.62f * 0.64f);
        }

        // ------------------------------------------------------------------ la bocca

        [Serializable] protected class Umore { public string quando, umore; }
        /// <summary>La faccia di chi sta a ogni posto; null se il suo modello non ha le forme del viso.</summary>
        protected readonly Faccia[] m_volto = new Faccia[4];

        /// <summary>La battuta sulla bocca di chi la dice, la faccia del momento, e la testa che l'accompagna. Gli altri stanno zitti.</summary>
        protected void Parla(int k, DialogueLine riga, List<Umore> umori, string quando)
        {
            for (int i = 0; i < m_volto.Length; i++) if (i != k) Tace(i);
            string umore = null;
            foreach (var u in umori) if (u.quando == quando) umore = u.umore;
            StartCoroutine(MuoveLaBocca(k, riga, umore));
        }

        readonly int[] m_parola = new int[4];

        IEnumerator MuoveLaBocca(int k, DialogueLine riga, string umore)
        {
            int mia = ++m_parola[k];
            var p = Mano(k);
            var f = m_volto[k];
            if (f != null) { f.Umore(umore); f.Parla(riga.text, riga.Durata); }
            p.Parla = true;
            yield return Aspetta(riga.Durata * 0.85f);
            if (m_parola[k] != mia) yield break;
            if (p != null) p.Parla = false;
            yield return Aspetta(1.2f);                       // la faccia resta ancora un momento
            if (m_parola[k] == mia && f != null) f.Umore(null);
        }

        protected void Tace(int k)
        {
            m_parola[k]++;
            var p = Mano(k);
            if (p != null) p.Parla = false;
            var f = m_volto[k];
            if (f == null) return;
            f.Zitto();
            f.Umore(null);
        }
    }
}
