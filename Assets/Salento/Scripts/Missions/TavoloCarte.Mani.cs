using System;
using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le mani di chi gioca a carte, uguali per tutti i tavoli: nessuna carta si muove da sola. Chi fa il mazzo lo prende nella sinistra, lo
    /// mescola e dà le carte con la destra, che le accompagna e poi le lascia scivolare finché il tavolo le frena; chi le riceve le
    /// raccoglie e le apre a ventaglio; chi cala sfila una carta e la batte sul tavolo. Qui c'è anche la bocca di chi parla.
    /// I posti a sedere sono numerati, 0 = chi gioca.
    /// </summary>
    public abstract partial class TavoloCarte
    {
        /// <summary>Chi sta al posto k, e da che parte del tavolo.</summary>
        protected abstract PosaCarte Mano(int k);
        protected abstract Quaternion Lato(int k);
        /// <summary>La carta i di n nel ventaglio di k. 'alza' = quella che si sta scegliendo; 'apre' = da 0, tutte pari in un mazzetto, a 1.</summary>
        protected abstract Posto InMano(int k, int i, int n, float alza, float apre = 1f);
        /// <summary>La sinistra di k si prepara a reggere il ventaglio.</summary>
        protected abstract void TieneLeCarte(int k);
        /// <summary>Dove sta il mazzo nella sinistra di chi dà le carte, visto dal suo posto.</summary>
        protected abstract Vector3 Pugno { get; }

        protected const float Riposa = 0.32f;                 // la mano che va o torna

        /// <summary>Quanto si va piano a questo tavolo: 1,5 = ogni gesto dura una volta e mezza.</summary>
        protected virtual float Calma => 1f;
        /// <summary>Più di 1 quando chi gioca ha fretta e salta avanti (mentre si danno le carte).</summary>
        protected float m_fretta = 1f;
        protected float Dt => Time.deltaTime * m_fretta / Calma;
        protected IEnumerator Pausa(float s) { for (float t = 0f; t < s; t += Dt) yield return null; }

        // ogni mano fa una cosa alla volta: chi comincia un movimento prende il numero, e quello di prima si ferma
        protected readonly int[] m_destra = new int[4], m_sinistra = new int[4];

        /// <summary>Il bordo destro della carta (o del mazzo), per chi sta al posto k: lì la stringono pollice e indice.</summary>
        protected Vector3 Bordo(int k, Transform carta)
        {
            Vector3 lato = carta.right * Largo * 0.42f;
            if (Vector3.Dot(lato, m_radice.rotation * Lato(k) * Vector3.right) < 0f) lato = -lato;
            return carta.position + lato - carta.up * (Alto * 0.05f);
        }

        /// <summary>La destra di k arriva su una cosa, che intanto può muoversi. 'ventaglio' = come la prende (vedi PosaCarte.DalVentaglio).</summary>
        protected IEnumerator Va(int k, Func<Vector3> dove, float ventaglio, float dura)
        {
            var p = Mano(k);
            int mia = ++m_destra[k];
            bool ferma = p.Tende < 0.05f;
            if (ferma) { p.Impugna = 0f; p.DalVentaglio = ventaglio; }
            Vector3 da = p.Destra;
            float tende = p.Tende, verso = p.DalVentaglio, impugna = p.Impugna;
            for (float t = 0f; t < 1f; t += Dt / dura)
            {
                float d = Dolce(t);
                Vector3 a = dove();
                p.Destra = ferma ? a : Vector3.Lerp(da, a, d) + Vector3.up * (Mathf.Sin(d * Mathf.PI) * Mathf.Min(0.03f, (a - da).magnitude * 0.12f));
                p.Tende = Mathf.Lerp(tende, 1f, t);
                p.DalVentaglio = Mathf.Lerp(verso, ventaglio, d);
                p.Impugna = Mathf.Lerp(impugna, 0f, d);
                yield return null;
                if (m_destra[k] != mia) yield break;
            }
            p.Destra = dove();
            p.Tende = 1f;
            p.DalVentaglio = ventaglio;
            p.Impugna = 0f;
        }

        /// <summary>La destra di k resta attaccata al bordo di una carta che si sposta.</summary>
        protected IEnumerator Accompagna(int k, Transform carta, float dura, float ventaglio)
        {
            var p = Mano(k);
            float verso = p.DalVentaglio;
            for (float t = 0f; t < 1f; t += Dt / dura)
            {
                p.Destra = Bordo(k, carta);
                p.DalVentaglio = Mathf.Lerp(verso, ventaglio, Dolce(t));
                yield return null;
            }
            p.Destra = Bordo(k, carta);
            p.DalVentaglio = ventaglio;
        }

        /// <summary>La destra torna a posarsi.</summary>
        protected IEnumerator Ritira(int k)
        {
            var p = Mano(k);
            int mia = ++m_destra[k];
            for (float t = p.Tende; t > 0f; t -= Dt / Riposa)
            {
                p.Tende = t;
                yield return null;
                if (p == null || !m_seduto || m_destra[k] != mia) yield break;
            }
            p.Tende = p.DalVentaglio = p.Impugna = 0f;
        }

        /// <summary>La sinistra va a reggere (1) o torna a posarsi (0).</summary>
        protected IEnumerator Reggi(int k, float meta)
        {
            var p = Mano(k);
            int mia = ++m_sinistra[k];
            while (p != null && m_seduto && m_sinistra[k] == mia && p.Regge != meta) { p.Regge = Mathf.MoveTowards(p.Regge, meta, Dt * 2.6f); yield return null; }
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
        static readonly Vector3 s_lungo = Vector3.ProjectOnPlane(new Vector3(0.22f, 0f, 1f), s_sopra).normalized;

        Posto InPugno(int k) => Gira(k, new Posto(Pugno, Quaternion.LookRotation(s_sopra, s_lungo)));

        /// <summary>La cima di una pila: lì si prende, e lì si posa.</summary>
        static Posto Cima(Transform pila) => new Posto(pila.localPosition + pila.localRotation * Vector3.forward * pila.localScale.z, pila.localRotation);

        /// <summary>La prima carta di una pila, coperta com'è.</summary>
        protected static Posto Coperta(Transform pila)
        {
            Posto a = Cima(pila);
            return new Posto(a.p, Quaternion.LookRotation(a.q * Vector3.back, a.q * Vector3.up));
        }

        void TieneIlMazzo(int k)
        {
            var p = Mano(k);
            Quaternion q = m_radice.rotation * Lato(k);
            p.Ventaglio = m_radice.position + q * (Pugno - s_lungo * 0.012f);
            p.SuCarte = q * s_lungo;
            p.FacciaCarte = q * s_sopra;
        }

        Vector3 BordoMazzo(int k) => Bordo(k, m_mazzo) + m_mazzo.forward * (m_mazzo.localScale.z * 0.8f);

        /// <summary>Chi dà le carte prende il mazzo dal tavolo e lo mescola come si fa qui: la destra lo tiene e ne lascia cadere un po' alla volta nella sinistra.</summary>
        protected IEnumerator PrendeEMescola(int k)
        {
            TieneIlMazzo(k);
            yield return Va(k, () => BordoMazzo(k), 0f, Riposa);
            StartCoroutine(Reggi(k, 1f));
            Vola(m_mazzo, InPugno(k), 0.42f, 0.05f);
            SalentoAudio.PlayUi("sfiora");
            yield return Accompagna(k, m_mazzo, 0.42f, 0.25f);
            int tutte = m_nelMazzo, colpi = 5;
            var p = Mano(k);
            for (int giro = 0; giro < 2; giro++)
            {
                // la destra se lo riprende tutto, lasciandone qualcuna sotto
                int sotto = Mathf.Min(tutte - 1, 4 + giro * 2), alto = tutte - sotto;
                Mazzo(sotto);
                Pila(m_mezzo, alto);
                SalentoAudio.PlayUi("mazzo");
                for (int c = 0; c < colpi; c++)
                {
                    // su, e giù di nuovo: la cima della sinistra cresce, quello che resta nella destra cala
                    for (float t = 0f; t < 1f; t += Dt / 0.17f)
                    {
                        Posto cima = Cima(m_mazzo);
                        float su = Mathf.Sin(t * Mathf.PI);
                        Metti(m_mezzo, new Posto(cima.p + cima.q * new Vector3(0f, -0.006f * su, 0.002f + 0.042f * su), cima.q * Quaternion.Euler(-9f * su, 0f, 0f)));
                        p.Destra = Bordo(k, m_mezzo) + m_mezzo.forward * (m_mezzo.localScale.z * 0.5f);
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
        }

        /// <summary>Il mazzo passa dalla sinistra al tavolo, portato dalla destra.</summary>
        protected IEnumerator PosaIlMazzo(int k, Posto dove)
        {
            yield return Va(k, () => BordoMazzo(k), 0.2f, 0.2f);
            Vola(m_mazzo, dove, 0.4f, 0.03f, () => SalentoAudio.PlayUi("cala"));
            StartCoroutine(Reggi(k, 0f));
            yield return Accompagna(k, m_mazzo, 0.4f, 0f);
        }

        // ------------------------------------------------------------------ dare, raccogliere, calare

        /// <summary>
        /// Chi dà le carte ne sfila un mazzetto da sopra e lo manda ad 'arrivo'. 'lascia' è dove la mano lo lascia andare, dal suo posto: se
        /// l'arrivo è più in là il mazzetto ci scivola da solo.
        /// </summary>
        protected IEnumerator Dai(int k, List<int> carte, int prima, int quante, Vector3 lascia, Posto arrivo)
        {
            yield return Va(k, () => BordoMazzo(k), 0.25f, 0.2f);
            Mazzo(m_nelMazzo - quante);
            Posto cima = Cima(m_mazzo);
            // il rovescio è uguale da tutte e due le parti: la carta esce girata come le conviene per arrivare
            Vector3 su = cima.q * Vector3.up, sotto = cima.q * Vector3.back;
            Quaternion giro = Quaternion.LookRotation(sotto, Vector3.Dot(arrivo.q * Vector3.up, su) < 0f ? -su : su);
            var cose = new Transform[quante];
            for (int i = 0; i < quante; i++)
            {
                cose[i] = m_carte[carte[prima + i]];
                Metti(cose[i], new Posto(cima.p - sotto * (i * Spesso), giro));
                cose[i].gameObject.SetActive(true);
            }
            yield return Lancia(k, cose, quante, lascia, arrivo, 0.0035f);
        }

        /// <summary>La destra porta un mazzetto coperto fino a 'lascia' e gli dà la spinta: da lì scivola fino ad 'arrivo', frenato dal tavolo.</summary>
        protected IEnumerator Lancia(int k, Transform[] cose, int quante, Vector3 lascia, Posto arrivo, float sparge)
        {
            const float Spinta = 0.24f, Curva = 0.11f;
            var p = Mano(k);
            Posto da = new Posto(cose[0].localPosition, cose[0].localRotation);
            Vector3 via = Lato(k) * lascia;
            via.y = arrivo.p.y;
            Vector3 corsa = arrivo.p - via;
            float resta = corsa.magnitude;
            bool scivola = resta > 0.03f;
            if (!scivola) { via = arrivo.p; corsa = arrivo.q * Vector3.up; }
            Vector3 verso = corsa.normalized, prima = scivola ? via - verso * Curva : (da.p + via) * 0.5f + Vector3.up * 0.045f;
            Vector3 punta = Vector3.ProjectOnPlane(da.q * Vector3.up, Vector3.up).normalized;
            Quaternion giro = scivola ? Quaternion.Slerp(Quaternion.LookRotation(Vector3.down, punta), arrivo.q, 0.4f) : arrivo.q;
            for (float t = 0f; t < 1f; t += Dt / Spinta)
            {
                float d = scivola ? t * t : Dolce(t);
                Vector3 dove = Vector3.Lerp(Vector3.Lerp(da.p, prima, d), Vector3.Lerp(prima, via, d), d);
                Pari(cose, quante, new Posto(dove, Quaternion.Slerp(da.q, giro, Dolce(t))));
                p.Destra = Bordo(k, cose[0]);
                p.DalVentaglio = Mathf.Lerp(0.25f, 0f, t);
                yield return null;
            }
            p.DalVentaglio = 0f;
            Pari(cose, quante, new Posto(via, giro));
            SalentoAudio.PlayUi("carta");
            if (!scivola) yield break;
            // chi sta sopra scappa un po' più avanti, e il mazzetto si apre
            float dura = Mathf.Max(0.12f, resta * Spinta / (2f * Curva)), storta = UnityEngine.Random.Range(-1.4f, 1.4f);
            for (int i = 0; i < quante; i++)
                Vola(cose[i], new Posto(arrivo.p + verso * (i * sparge) + Vector3.up * (i * Spesso), Quaternion.AngleAxis(i * storta, Vector3.up) * arrivo.q), dura, 0f, null, Moto.Frena);
            for (float t = 0f; t < 1f; t += Dt / 0.07f) { p.Destra += (m_radice.rotation * verso * 0.55f + Vector3.up * 0.3f) * (Dt * (1f - t)); yield return null; }
        }

        /// <summary>Un mazzetto coperto e pari: la prima sotto, le altre sopra.</summary>
        static void Pari(Transform[] cose, int quante, Posto a)
        {
            Vector3 su = a.q * Vector3.back * Spesso;
            for (int i = 0; i < quante; i++) Metti(cose[i], new Posto(a.p + su * i, a.q));
        }

        /// <summary>Chi ha ricevuto le carte le raccoglie con la destra, le passa nella sinistra e le apre a ventaglio.</summary>
        protected IEnumerator Apre(int k, List<int> mano)
        {
            int n = mano.Count;
            Transform sopra = m_carte[mano[0]], ultima = m_carte[mano[n - 1]];
            foreach (int c in mano) if (m_carte[c].localPosition.y > sopra.localPosition.y) sopra = m_carte[c];
            Mano(k).Guarda = Mondo(InMano(k, n / 2, n, 0f).p);
            yield return Va(k, () => Bordo(k, sopra), 0f, Riposa);
            // prima le mette pari sul tavolo, poi le alza
            Posto qui = new Posto(sopra.localPosition, sopra.localRotation);
            for (int i = 0; i < n; i++) Vola(m_carte[mano[i]], new Posto(new Vector3(qui.p.x, Piano + 0.001f + (n - 1 - i) * Spesso, qui.p.z), qui.q), 0.13f, 0f);
            SalentoAudio.PlayUi("sfiora");
            yield return Accompagna(k, sopra, 0.14f, 0f);
            while (Mano(k).Regge > 0f) yield return null;      // chi le ha date sta ancora posando la sinistra
            TieneLeCarte(k);
            StartCoroutine(Reggi(k, 1f));
            for (int i = 0; i < n; i++) Vola(m_carte[mano[i]], InMano(k, i, n, 0f, 0f), 0.46f, 0.02f);
            yield return Accompagna(k, ultima, 0.46f, 1f);
            SalentoAudio.PlayUi("carta");
            for (float t = 0f; t < 1f; t += Dt / 0.34f)
            {
                for (int i = 0; i < n; i++) Metti(m_carte[mano[i]], InMano(k, i, n, 0f, Dolce(t)));
                Mano(k).Destra = Bordo(k, ultima);
                yield return null;
            }
            for (int i = 0; i < n; i++) Metti(m_carte[mano[i]], InMano(k, i, n, 0f));
            StartCoroutine(Ritira(k));
        }

        /// <summary>Una carta dal ventaglio al tavolo: la destra la sfila verso l'alto, la porta sopra al suo posto e ce la batte. 'sfilata' = è uscita, il ventaglio si stringe.</summary>
        protected IEnumerator Cala(int k, Transform carta, Posto a, Action sfilata)
        {
            yield return Va(k, () => Bordo(k, carta), 1f, Mano(k).Tende < 0.5f ? Riposa : 0.2f);
            Vola(carta, new Posto(carta.localPosition + carta.localRotation * Vector3.up * 0.06f, carta.localRotation), 0.12f, 0f, null, Moto.Parte);
            yield return Accompagna(k, carta, 0.12f, 1f);
            sfilata();
            Vector3 destra = Lato(k) * Vector3.right;
            Vola(carta, new Posto(a.p + Vector3.up * 0.045f, Quaternion.AngleAxis(-22f, destra) * a.q), 0.27f, 0.02f);
            yield return Accompagna(k, carta, 0.27f, 0f);
            Vola(carta, a, 0.075f, 0f, () => SalentoAudio.PlayUi("cala"), Moto.Parte);
            yield return Accompagna(k, carta, 0.09f, 0f);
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
