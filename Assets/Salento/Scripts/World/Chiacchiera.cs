using System.Collections.Generic;
using Salento.Core;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Due o tre passanti fermi a parlare, faccia a faccia. Uno parla coi gesti dei dialoghi (Core/Gesti.cs), gli altri ascoltano e ogni
    /// tanto annuiscono, poi tocca a un altro. Alla fine si salutano e ognuno va per la sua strada; se uno scappa, smettono.
    /// La fanno andare avanti gli stessi passanti (SalentoWalker.Update), non c'è nessun altro oggetto.
    /// </summary>
    public class Chiacchiera
    {
        class Uno
        {
            public SalentoWalker w;
            public Ped ped;
            public Vector3 posto;
            public bool arrivato;
            public string gesto, poi;       // poi: che cosa riprende a fare quando ha finito di annuire
            public float poiQuando;
        }

        const float Distanza = 1.2f;        // fra due che parlano: le mani non si toccano
        const float Dissolvenza = 0.35f;    // da un gesto all'altro, come nelle scene delle missioni
        const float Vicino = 12f;           // da quanto lontano ci si riconosce

        readonly List<Uno> m_chi = new List<Uno>();
        readonly Vector3 m_centro;
        Uno m_parla;
        float m_turno, m_cenno, m_fine, m_saluto, m_aspettaFino;
        int m_frame = -1;

        Chiacchiera(Vector3 centro)
        {
            m_centro = centro;
            m_aspettaFino = Time.time + 12f;
        }

        /// <summary>I posti di quanti stanno in cerchio attorno a un punto: due uno di fronte all'altro lungo la via, tre a triangolo.</summary>
        public static Vector3 Posto(Vector3 centro, Vector3 lungo, int k, int quanti) =>
            centro + Quaternion.Euler(0f, k * 360f / quanti, 0f) * lungo.normalized * (quanti > 2 ? 0.75f : Distanza * 0.5f);

        /// <summary>Gente che sta già parlando quando la si incontra.</summary>
        public static void Insieme(List<SalentoWalker> chi, Vector3 centro)
        {
            var c = new Chiacchiera(centro);
            foreach (var w in chi) c.Entra(w, w.transform.position);
        }

        /// <summary>Uno che si è fermato sul marciapiede vede qualcuno che conosce: quello lo raggiunge e si mettono a parlare. Falso se non c'è nessuno.</summary>
        public static bool Incontra(SalentoWalker w, List<SalentoWalker> gente, Vector3 lungo)
        {
            Vector3 qui = w.transform.position;
            foreach (var altro in gente)
            {
                if (altro == null || altro == w || !altro.Libero) continue;
                Vector3 la = altro.transform.position, d = Piano(la - qui);
                if (d.sqrMagnitude > Vicino * Vicino || d.sqrMagnitude < 1f || Mathf.Abs(la.y - qui.y) > 0.6f) continue;
                if (Physics.Linecast(qui + Vector3.up * 1.2f, la + Vector3.up * 1.2f, out var muro, ~0, QueryTriggerInteraction.Ignore)
                    && muro.collider.transform.root != altro.transform.root) continue;
                // lungo il marciapiede, dalla parte da cui arriva: non in mezzo alla strada
                Vector3 verso = lungo.sqrMagnitude > 0.01f ? lungo.normalized * (Vector3.Dot(lungo, d) < 0f ? -1f : 1f) : d.normalized;
                Vector3 posto = qui + verso * Distanza;
                if (Physics.CheckCapsule(posto + Vector3.up * 0.5f, posto + Vector3.up * 1.6f, 0.25f, ~0, QueryTriggerInteraction.Ignore)) continue;
                var c = new Chiacchiera((qui + posto) * 0.5f);
                c.Entra(w, qui);
                c.Entra(altro, posto);
                return true;
            }
            return false;
        }

        void Entra(SalentoWalker w, Vector3 posto)
        {
            m_chi.Add(new Uno { w = w, ped = w.Ped, posto = posto });
            w.Chiacchiera = this;
        }

        /// <summary>Chi sta parlando, e gli si lasciano almeno quei secondi (sopra la testa gli compare una frase). null se si stanno ancora avvicinando.</summary>
        public Ped ChiParla(float secondi)
        {
            if (m_parla == null || m_saluto > 0f) return null;
            m_turno = Mathf.Max(m_turno, Time.time + secondi);
            return m_parla.ped;
        }

        /// <summary>Ogni passante lo chiama a ogni fotogramma finché sta qui.</summary>
        public void Segui(SalentoWalker w)
        {
            for (int i = 0; i < m_chi.Count; i++)
                if (m_chi[i].w == w) { Muovi(m_chi[i]); break; }
            if (m_frame == Time.frameCount) return;
            m_frame = Time.frameCount;
            Avanti();
        }

        void Muovi(Uno u)
        {
            Vector3 qui = u.w.transform.position, d = Piano(u.posto - qui), dentro = Piano(m_centro - qui);
            if (!u.arrivato)
            {
                if (d.sqrMagnitude > 0.3f * 0.3f)
                {
                    u.ped.IsWalkOn = true;
                    u.ped.IsRunOn = false;
                    u.ped.Movement = d.sqrMagnitude < 1.5f * 1.5f ? d.normalized : u.ped.PathDirection(u.posto);
                    return;
                }
                u.arrivato = true;
                Fa(u, Gesti.ComeAscolta(u.ped));
            }
            u.w.Stand();
            if (dentro.sqrMagnitude < 0.01f) return;
            var giro = Quaternion.LookRotation(dentro);
            if (Quaternion.Angle(u.w.transform.rotation, giro) > 3f)
                u.w.transform.rotation = Quaternion.RotateTowards(u.w.transform.rotation, giro, 200f * Time.deltaTime);
        }

        void Avanti()
        {
            float ora = Time.time;
            bool tutti = true;
            for (int i = m_chi.Count - 1; i >= 0; i--)
            {
                var u = m_chi[i];
                if (u.w == null || u.ped == null) { m_chi.RemoveAt(i); continue; }
                if (u.ped.IsDead || u.ped.IsInCraft || u.ped.ATerra) { Lascia(u.w); return; }
                tutti &= u.arrivato;
                if (u.poiQuando > 0f && ora >= u.poiQuando) Fa(u, u.poi);
            }
            if (m_chi.Count < 2 || (!tutti && ora > m_aspettaFino) || (m_saluto > 0f && ora >= m_saluto)) { Sciogli(); return; }
            if (!tutti || m_saluto > 0f) return;
            if (m_fine <= 0f) { m_fine = ora + Random.Range(15f, 45f); m_turno = ora + Random.Range(0.4f, 1.2f); }

            if (ora >= m_turno)
            {
                if (ora < m_fine) Tocca();
                else
                {
                    m_saluto = ora + 2f;
                    foreach (var u in m_chi) { u.ped.IsTalking = false; Mossa(u, "si", null); }
                }
            }
            else if (m_cenno > 0f && ora >= m_cenno)
            {
                m_cenno = 0f;
                var u = m_chi[Random.Range(0, m_chi.Count)];
                if (u != m_parla) Mossa(u, "si", Gesti.ComeAscolta(u.ped));
            }
        }

        /// <summary>Parla un altro.</summary>
        void Tocca()
        {
            var prima = m_parla;
            do m_parla = m_chi[Random.Range(0, m_chi.Count)]; while (m_parla == prima);
            bool ride = Random.value < 0.15f;
            float quanto = ride ? Random.Range(2f, 3.5f) : Random.Range(3f, 7f);
            m_turno = Time.time + quanto;
            m_cenno = Random.value < 0.6f ? Time.time + quanto * Random.Range(0.4f, 0.7f) : 0f;
            foreach (var u in m_chi)
            {
                u.ped.IsTalking = u == m_parla;
                if (u == prima) Fa(u, Gesti.ComeAscolta(u.ped));
                else if (u == m_parla)
                    Fa(u, !ride && Random.value < 0.06f ? "Gesticola" : Gesti.Scegli("parla", ride ? "felice" : "", u.ped.Donna, u.gesto));
            }
        }

        void Fa(Uno u, string stato)
        {
            u.poiQuando = 0f;
            u.gesto = stato;
            u.ped.Gesto(stato ?? "A piedi", 0f, Dissolvenza);
        }

        void Mossa(Uno u, string quale, string poi)
        {
            string id = Gesti.Scegli("mossa", quale, u.ped.Donna);
            if (id == null) return;
            Fa(u, id);
            u.poi = poi;
            u.poiQuando = Time.time + Gesti.Trova(id).durata * 0.9f - Dissolvenza;     // al 90% il controller lo rimetterebbe fermo
        }

        /// <summary>Uno se ne va (scappa, cade): se resta uno solo la chiacchiera è finita.</summary>
        public void Lascia(SalentoWalker w)
        {
            for (int i = m_chi.Count - 1; i >= 0; i--)
                if (m_chi[i].w == w)
                {
                    if (m_chi[i] == m_parla) { m_parla = null; m_turno = 0f; }
                    Esce(m_chi[i]);
                    m_chi.RemoveAt(i);
                }
            if (m_chi.Count < 2) Sciogli();
        }

        void Sciogli()
        {
            foreach (var u in m_chi) if (u.w != null) { Esce(u); u.w.Riparte(Random.Range(0.1f, 1.2f)); }
            m_chi.Clear();
        }

        static void Esce(Uno u)
        {
            if (u.ped != null) u.ped.IsTalking = false;
            u.w.Chiacchiera = null;
        }

        static Vector3 Piano(Vector3 v) { v.y = 0f; return v; }
    }
}
