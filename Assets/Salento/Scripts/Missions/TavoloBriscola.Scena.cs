using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello che si vede al tavolo di briscola: le quaranta carte, il mazzo, le prese, i soldi, il quaderno coi punti, e le
    /// inquadrature. Le misure sono in metri dal centro del tavolo, a terra; chi gioca sta dalla parte delle z negative. Carte,
    /// banconote e movimenti sono in TavoloCarte.
    /// </summary>
    public partial class TavoloBriscola
    {
        const float Sedile = 0.6f;

        readonly Transform[] m_prese = new Transform[2], m_soldi = new Transform[2];
        readonly int[] m_quante = new int[2];     // carte in ogni mucchio delle prese
        TextMesh m_nomi, m_punteggio;

        /// <summary>Tutto quello che serve per giocare, nascosto finché non ci si siede.</summary>
        void Apparecchia()
        {
            for (int i = 0; i < 40; i++) m_carte[i] = Oggetto("carta", s_facce[i]);
            m_mazzo = Oggetto("mazzo", s_mazzo);
            m_mezzo = Oggetto("mazzo", s_mazzo);
            for (int s = 0; s < 2; s++)
            {
                m_prese[s] = Oggetto("prese", s_mazzo);
                m_soldi[s] = Oggetto("soldi", s_banconote[0]);
            }
            var pagina = Oggetto("quaderno", s_pagina);
            Metti(pagina, s_quaderno);
            pagina.gameObject.SetActive(true);
            Vector3 su = Vector3.up * 0.0012f, destra = s_quaderno.q * Vector3.left, alto = s_quaderno.q * Vector3.up;
            Quaternion giro = s_quaderno.q * Quaternion.Euler(0f, 180f, 0f);      // le scritte si leggono da dietro, le carte da davanti
            Color penna = new Color32(38, 52, 104, 255);
            m_nomi = Scritta("nomi", s_quaderno.p + su + alto * 0.046f - destra * 0.066f, giro, 0.027f, TextAnchor.UpperLeft, penna);
            m_punteggio = Scritta("punti", s_quaderno.p + su + alto * 0.046f + destra * 0.062f, giro, 0.027f, TextAnchor.UpperRight, penna);
            var valori = Scritta("valori", s_quaderno.p + su - alto * 0.044f - destra * 0.066f, giro, 0.0145f, TextAnchor.LowerLeft, penna);
            valori.text = "asso 11   tre 10   re 4\ncavallo 3   fante 2";
        }

        // ------------------------------------------------------------------ posti

        /// <summary>Lo stesso posto visto dall'altra parte del tavolo.</summary>
        static Posto Di(int chi, Posto a)
        {
            if (chi == 0) return a;
            var q = Quaternion.Euler(0f, 180f, 0f);
            return new Posto(q * a.p, q * a.q);
        }

        static readonly Posto s_quaderno = Piatta(-0.235f, 0.088f, -6f);
        // dove la sinistra stringe le carte e verso dove guardano: chi gioca le tiene basse sotto gli occhi, l'altro dritte davanti al petto
        static readonly Vector3[] s_ventaglio = { new Vector3(-0.045f, 0.94f, -0.315f), new Vector3(-0.035f, 0.985f, -0.265f) };
        static readonly Vector3[] s_faccia = { new Vector3(0.06f, 0.80f, -0.60f).normalized, new Vector3(0.10f, 0.42f, -0.90f).normalized };
        const float Alzata = 0.032f;                    // quanto esce dal ventaglio la carta scelta
        const float GradiCarta = 25f, Perno = 0.07f;       // il perno del ventaglio sta ben sotto le carte: di ognuna se ne vedono due terzi

        static Posto NelMazzo(int sotto) => Piatta(0.235f, 0.005f, 3f, sotto * Spesso, true);
        static Posto BriscolaScoperta => Piatta(0.187f, 0.004f, -88f, 0.0012f);
        static Posto InTerra(int chi, int ordine) => Di(chi, Piatta(0.004f, -0.052f, chi == 0 ? -5f : 7f, 0.001f + ordine * 0.0012f));
        static Posto Presa(int chi, int quante) => Di(chi, Piatta(-0.262f, -0.19f, 5f + quante * 37 % 11 - 5f, quante * Spesso, true));
        static Posto Soldi(int chi) => chi == 0 ? Piatta(-0.2f, -0.047f, 7f, 0.0018f) : Piatta(-0.226f, -0.016f, -8f);

        static Vector3 SuVentaglio(int chi) => Vector3.ProjectOnPlane(Vector3.up * 0.35f + Vector3.forward * (chi == 0 ? 1f : 0.2f), s_faccia[chi]).normalized;

        protected override Vector3 Pugno => new Vector3(-0.045f, 0.872f, -0.24f);

        protected override void Ventaglio(int chi, out Vector3 dove, out Vector3 su, out Vector3 faccia)
        {
            dove = s_ventaglio[chi];
            su = SuVentaglio(chi);
            faccia = s_faccia[chi];
        }

        /// <summary>La carta i di n nel ventaglio; 'alza' = quella che si sta scegliendo.</summary>
        protected override Posto InMano(int chi, int i, int n, float alza, float apre = 1f)
        {
            Vector3 f = s_faccia[chi], su = SuVentaglio(chi);
            Quaternion giro = Quaternion.AngleAxis((i - (n - 1) * 0.5f) * GradiCarta * apre, -f);
            Vector3 verso = giro * su;
            return Di(chi, new Posto(s_ventaglio[chi] - su * Perno + verso * (Perno + Alto * 0.42f + alza * Alzata) + f * (i * 0.0012f + alza * 0.004f), Quaternion.LookRotation(f, verso)));
        }

        /// <summary>Su quale carta del ventaglio sta la freccia del mouse, -1 = nessuna. Prima quella alzata, che sta davanti alle altre.</summary>
        int SottoIlPuntatore(List<int> mano)
        {
            if (m_cam == null) return -1;
            Ray r = m_cam.ScreenPointToRay(Input.mousePosition);
            if (m_scelta < mano.Count && Tocca(r, m_carte[mano[m_scelta]])) return m_scelta;
            // poi le carte come stanno a riposo: alzandosi una scivola via da sotto la freccia, e si finirebbe sulla vicina
            for (int i = mano.Count - 1; i >= 0; i--) if (Tocca(r, m_carte[mano[i]], Alzata * Dolce(m_alza[i]))) return i;
            return -1;
        }

        static bool Tocca(Ray r, Transform carta, float sotto = 0f)
        {
            float d = Vector3.Dot(carta.forward, r.direction);
            if (Mathf.Abs(d) < 0.0001f) return false;
            float t = Vector3.Dot(carta.position - r.origin, carta.forward) / d;
            if (t <= 0f) return false;
            Vector3 q = carta.InverseTransformPoint(r.origin + r.direction * t);
            return Mathf.Abs(q.x) <= Largo * 0.5f && q.y <= Alto * 0.5f && q.y >= -Alto * 0.5f - sotto;
        }

        void MostraMazzo(int quante)
        {
            Mazzo(quante);
            Metti(m_mazzo, new Posto(NelMazzo(0).p, Piatta(0f, 0f, 3f).q));
        }

        void MostraPrese(int chi)
        {
            m_prese[chi].gameObject.SetActive(m_quante[chi] > 0);
            Metti(m_prese[chi], Di(chi, Piatta(-0.262f, -0.19f, 5f, 0f)));
            m_prese[chi].localScale = new Vector3(1f, 1f, Mathf.Max(1, m_quante[chi]) * Spesso);
        }

        void MostraSoldi(int taglio)
        {
            for (int s = 0; s < 2; s++)
            {
                m_soldi[s].GetComponent<MeshFilter>().sharedMesh = s_banconote[taglio];
                Metti(m_soldi[s], Soldi(s));
                m_soldi[s].gameObject.SetActive(true);
            }
        }

        // ------------------------------------------------------------------ inquadrature

        enum Vista { Fianco, Mano, Tavolo, Avversario }
        Vista m_vista;
        float m_lato = 1f;
        bool m_stacco;

        void Inquadra(Vista v, bool subito = false)
        {
            bool taglio = subito || (v == Vista.Fianco) != (m_vista == Vista.Fianco);     // da fuori agli occhi si stacca, non si vola
            m_vista = v;
            if (taglio) m_stacco = true;
            if (m_io != null) m_io.Testa(v == Vista.Fianco);
        }

        void MuoviCamera(float dt)
        {
            if (m_cam == null) return;
            Vector3 dove;
            Quaternion giro;
            if (m_vista == Vista.Fianco)
            {
                dove = m_radice.TransformPoint(new Vector3(1.55f * m_lato, 1.52f, -0.98f));
                giro = Quaternion.LookRotation(m_radice.TransformPoint(new Vector3(0f, 0.92f, 0.02f)) - dove, Vector3.up);
                m_campo = 40f;
            }
            else
            {
                dove = m_io.Occhi;
                giro = Sguardo(m_vista == Vista.Mano ? 50f : m_vista == Vista.Tavolo ? 46f : 20f, 0f, m_vista == Vista.Avversario ? 52f : 47f, 7f, m_stacco, dt);
            }
            m_stacco = false;
            m_cam.transform.SetPositionAndRotation(dove, giro);
            m_cam.fieldOfView = m_campo;
        }

        /// <summary>L'inquadratura di fianco va dalla parte dove non ci sono muri.</summary>
        void ScegliLato()
        {
            m_lato = 1f;
            Vector3 centro = m_radice.TransformPoint(new Vector3(0f, 1.3f, 0f));
            float Libero(float l)
            {
                Vector3 v = m_radice.TransformPoint(new Vector3(1.55f * l, 1.52f, -0.98f)) - centro;
                return Physics.SphereCast(centro, 0.12f, v.normalized, out var h, v.magnitude, ~0, QueryTriggerInteraction.Ignore) ? h.distance : 99f;
            }
            if (Libero(-1f) > Libero(1f) + 0.05f) m_lato = -1f;
        }
    }
}
