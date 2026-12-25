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

        Transform m_mazzo;
        readonly Transform[] m_prese = new Transform[2], m_soldi = new Transform[2];
        readonly int[] m_quante = new int[2];     // carte in ogni mucchio delle prese
        TextMesh m_nomi, m_punteggio;

        /// <summary>Tutto quello che serve per giocare, nascosto finché non ci si siede.</summary>
        void Apparecchia()
        {
            for (int i = 0; i < 40; i++) m_carte[i] = Oggetto("carta", s_facce[i]);
            m_mazzo = Oggetto("mazzo", s_mazzo);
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
        static readonly Vector3[] s_ventaglio = { new Vector3(-0.045f, 0.94f, -0.315f), new Vector3(-0.035f, 0.985f, -0.335f) };
        static readonly Vector3[] s_faccia = { new Vector3(0.06f, 0.80f, -0.60f).normalized, new Vector3(0.10f, 0.42f, -0.90f).normalized };
        const float Alzata = 0.032f;                    // quanto esce dal ventaglio la carta scelta
        const float GradiCarta = 25f, Perno = 0.07f;       // il perno del ventaglio sta ben sotto le carte: di ognuna se ne vedono due terzi

        static Posto NelMazzo(int sotto) => Piatta(0.235f, 0.005f, 3f, sotto * Spesso, true);
        static Posto BriscolaScoperta => Piatta(0.187f, 0.004f, -88f, 0.0012f);
        static Posto InTerra(int chi, int ordine) => Di(chi, Piatta(0.004f, -0.052f, chi == 0 ? -5f : 7f, 0.001f + ordine * 0.0012f));
        static Posto Presa(int chi, int quante) => Di(chi, Piatta(-0.262f, -0.19f, 5f + quante * 37 % 11 - 5f, quante * Spesso, true));
        static Posto Soldi(int chi) => chi == 0 ? Piatta(-0.2f, -0.047f, 7f, 0.0018f) : Piatta(-0.226f, -0.016f, -8f);

        static Vector3 SuVentaglio(int chi) => Vector3.ProjectOnPlane(Vector3.up * 0.35f + Vector3.forward * (chi == 0 ? 1f : 0.2f), s_faccia[chi]).normalized;

        /// <summary>La carta i di n nel ventaglio; 'alza' = quella che si sta scegliendo.</summary>
        static Posto InMano(int chi, int i, int n, float alza)
        {
            Vector3 f = s_faccia[chi], su = SuVentaglio(chi);
            Quaternion giro = Quaternion.AngleAxis((i - (n - 1) * 0.5f) * GradiCarta, -f);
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
            m_mazzo.gameObject.SetActive(quante > 0);
            Metti(m_mazzo, NelMazzo(0));
            m_mazzo.localRotation = Piatta(0f, 0f, 3f).q;
            m_mazzo.localScale = new Vector3(1f, 1f, Mathf.Max(1, quante) * Spesso);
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

        /// <summary>Il bordo destro della carta, dove la stringono pollice e indice di chi la muove.</summary>
        Vector3 Bordo(int chi, Transform carta)
        {
            Vector3 destra = m_radice.right * (chi == 0 ? 1f : -1f);
            Vector3 lato = carta.right * Largo * 0.42f;
            if (Vector3.Dot(lato, destra) < 0f) lato = -lato;
            return carta.position + lato - carta.up * (Alto * 0.05f);
        }

        // ------------------------------------------------------------------ inquadrature

        enum Vista { Fianco, Mano, Tavolo, Avversario }
        Vista m_vista;
        float m_lato = 1f, m_campo, m_stacco;
        Vector3 m_camera, m_punto;

        void Inquadra(Vista v, bool subito = false)
        {
            bool taglio = subito || (v == Vista.Fianco) != (m_vista == Vista.Fianco);     // da fuori agli occhi si stacca, non si vola
            m_vista = v;
            if (taglio) m_stacco = 1f;
            if (m_io != null) m_io.Testa(v == Vista.Fianco);
        }

        void MuoviCamera(float dt)
        {
            if (m_cam == null) return;
            Vector3 dove, punto;
            float campo;
            if (m_vista == Vista.Fianco)
            {
                dove = m_radice.TransformPoint(new Vector3(1.55f * m_lato, 1.52f, -0.98f));
                punto = m_radice.TransformPoint(new Vector3(0f, 0.92f, 0.02f));
                campo = 40f;
            }
            else
            {
                dove = m_io.Occhi;
                float giu = m_vista == Vista.Mano ? 50f : m_vista == Vista.Tavolo ? 46f : 20f;
                campo = m_vista == Vista.Avversario ? 52f : 47f;
                punto = dove + m_radice.rotation * Quaternion.Euler(giu, 0f, 0f) * Vector3.forward;
            }
            float k = m_stacco > 0f ? 1f : 1f - Mathf.Exp(-5f * dt);
            m_stacco = 0f;
            m_camera = m_vista == Vista.Fianco ? Vector3.Lerp(m_camera, dove, k) : dove;
            m_punto = k >= 1f ? punto : m_camera + Vector3.Slerp(m_punto - m_camera, punto - m_camera, k);
            m_campo = Mathf.Lerp(m_campo, campo, k);
            m_cam.transform.SetPositionAndRotation(m_camera, Quaternion.LookRotation(m_punto - m_camera, Vector3.up));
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
