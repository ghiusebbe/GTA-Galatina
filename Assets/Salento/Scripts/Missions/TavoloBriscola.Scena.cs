using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello che si vede al tavolo di briscola: le quaranta carte, il mazzo, le prese, i soldi, il quaderno coi punti, e le
    /// inquadrature. Le misure sono in metri dal centro del tavolo, a terra; chi gioca sta dalla parte delle z negative. Le figure
    /// vengono tutte da Resources/Salento/Carte/carte.png (Tools/genera_carte.py): un materiale solo.
    /// </summary>
    public partial class TavoloBriscola
    {
        const float Piano = 0.756f, Largo = 0.064f, Alto = 0.1057f, Spesso = 0.00045f, Sedile = 0.6f;
        const int Foglio = 2048;

        /// <summary>Un posto sul tavolo: dove sta la carta, com'è girata (z = la faccia, y = il lato alto della figura).</summary>
        struct Posto { public Vector3 p; public Quaternion q; public Posto(Vector3 p, Quaternion q) { this.p = p; this.q = q; } }

        class Volo { public Transform cosa; public Posto da, a; public float t, dura, arco; public System.Action arriva; }

        Transform m_radice;                       // il tavolo in cui si gioca, o il più vicino
        readonly Transform[] m_carte = new Transform[40];
        Transform m_mazzo;
        readonly Transform[] m_prese = new Transform[2], m_soldi = new Transform[2];
        readonly int[] m_quante = new int[2];     // carte in ogni mucchio delle prese
        TextMesh m_nomi, m_punteggio;
        readonly List<Volo> m_voli = new List<Volo>();
        static Mesh[] s_facce, s_banconote;
        static Mesh s_mazzo, s_pagina;
        static Material s_mat, s_penna;
        static Font s_font;
        static readonly int[] s_tagli = { 5, 10, 20, 50, 100 };

        // ------------------------------------------------------------------ forme

        static readonly Vector2[] s_posti = { new Vector2(216f, 1348f), new Vector2(824f, 1348f), new Vector2(1432f, 1348f), new Vector2(780f, 1687f), new Vector2(1388f, 1687f) };       // le banconote: POSTI in Tools/genera_carte.py
        static Rect Uv(float x, float y, float w, float h) => new Rect(x / Foglio, 1f - (y + h) / Foglio, w / Foglio, h / Foglio);

        /// <summary>Un cartoncino con gli angoli tondi, faccia verso z e rovescio dietro.</summary>
        static Mesh Cartoncino(string nome, float w, float h, float raggio, Rect davanti, Rect dietro)
        {
            const int Fette = 4;
            var bordo = new List<Vector2>();
            for (int a = 0; a < 4; a++)
            {
                float cx = (a == 0 || a == 3 ? 1f : -1f) * (w * 0.5f - raggio), cy = (a < 2 ? 1f : -1f) * (h * 0.5f - raggio);
                for (int k = 0; k <= Fette; k++)
                {
                    float g = (a + k / (float)Fette) * Mathf.PI * 0.5f;
                    bordo.Add(new Vector2(cx + Mathf.Cos(g) * raggio, cy + Mathf.Sin(g) * raggio));
                }
            }
            int n = bordo.Count;
            var v = new Vector3[n * 2]; var nn = new Vector3[n * 2]; var uv = new Vector2[n * 2];
            var t = new List<int>();
            for (int i = 0; i < n; i++)
            {
                float fx = bordo[i].x / w + 0.5f, fy = bordo[i].y / h + 0.5f;
                v[i] = new Vector3(bordo[i].x, bordo[i].y, Spesso * 0.5f);
                v[n + i] = new Vector3(bordo[i].x, bordo[i].y, -Spesso * 0.5f);
                nn[i] = Vector3.forward; nn[n + i] = Vector3.back;
                // chi guarda la faccia (da z positivo) ha le x che crescono verso sinistra
                uv[i] = new Vector2(davanti.x + davanti.width * (1f - fx), davanti.y + davanti.height * fy);
                uv[n + i] = new Vector2(dietro.x + dietro.width * fx, dietro.y + dietro.height * fy);
                if (i < 2) continue;
                t.Add(0); t.Add(i - 1); t.Add(i);
                t.Add(n); t.Add(n + i); t.Add(n + i - 1);
            }
            var m = new Mesh { name = nome };
            m.vertices = v; m.normals = nn; m.uv = uv; m.triangles = t.ToArray();
            m.RecalculateBounds();
            return m;
        }

        /// <summary>Un mazzetto alto un'unità: sopra il rovescio, ai lati il bordo di carta. L'altezza la dà la scala.</summary>
        static Mesh Mazzetto(Rect sopra, Rect lati)
        {
            float x = Largo * 0.5f, y = Alto * 0.5f;
            Vector3[] a = { new Vector3(-x, -y, 0f), new Vector3(x, -y, 0f), new Vector3(x, y, 0f), new Vector3(-x, y, 0f) };
            var v = new List<Vector3>(); var nn = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>();
            for (int i = 0; i < 4; i++) { v.Add(a[i] + Vector3.forward); nn.Add(Vector3.forward); uv.Add(new Vector2(i == 0 || i == 3 ? sopra.xMax : sopra.x, i < 2 ? sopra.y : sopra.yMax)); }
            t.AddRange(new[] { 0, 1, 2, 0, 2, 3 });
            for (int i = 0; i < 4; i++)
            {
                Vector3 p = a[i], q = a[(i + 1) % 4], n = Vector3.Cross(q - p, Vector3.forward).normalized;
                int b = v.Count;
                v.Add(p); v.Add(q); v.Add(q + Vector3.forward); v.Add(p + Vector3.forward);
                for (int k = 0; k < 4; k++) { nn.Add(n); uv.Add(lati.center); }
                t.AddRange(new[] { b, b + 1, b + 2, b, b + 2, b + 3 });
            }
            var m = new Mesh { name = "mazzetto" };
            m.vertices = v.ToArray(); m.normals = nn.ToArray(); m.uv = uv.ToArray(); m.triangles = t.ToArray();
            m.RecalculateBounds();
            return m;
        }

        static bool Prepara()
        {
            if (s_mat != null && s_facce != null) return true;
            var tex = Resources.Load<Texture2D>("Salento/Carte/carte");
            if (tex == null) return false;
            s_mat = SalentoWorld.Instance.Materials.Get("carte_briscola", Color.white, 0.18f, tex);
            Rect dorso = Uv(1f, 1349f, 202f, 335f), bianco = Uv(1000f, 2004f, 40f, 40f);
            s_facce = new Mesh[40];
            for (int i = 0; i < 40; i++)
                s_facce[i] = Cartoncino("carta_" + i, Largo, Alto, 0.0042f, Uv(i % 10 * 204f + 1f, i / 10 * 337f + 1f, 202f, 335f), dorso);
            s_banconote = new Mesh[5];
            for (int i = 0; i < 5; i++)
            {
                Rect r = Uv(s_posti[i].x + 1f, s_posti[i].y + 1f, 598f, 307f);
                s_banconote[i] = Cartoncino("banconota_" + s_tagli[i], 0.128f, 0.066f, 0.001f, r, r);
            }
            s_mazzo = Mazzetto(dorso, bianco);
            s_pagina = Cartoncino("quaderno", 0.172f, 0.114f, 0.004f, Uv(1f, 1688f, 510f, 338f), bianco);
            s_font = Resources.Load<Font>("Salento/Carte/CaveatBrush");
            var sh = Resources.Load<Shader>("Salento/Scritta");
            if (s_font != null && sh != null) s_penna = new Material(sh) { mainTexture = s_font.material.mainTexture, name = "penna_briscola" };
            return true;
        }

        Transform Oggetto(string nome, Mesh mesh)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(m_radice, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = s_mat;
            go.SetActive(false);
            return go.transform;
        }

        TextMesh Scritta(string nome, Vector3 dove, float alta, TextAnchor da)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(m_radice, false);
            go.transform.localPosition = dove;
            go.transform.localRotation = s_quaderno.q * Quaternion.Euler(0f, 180f, 0f);      // le scritte si leggono da dietro, le carte da davanti
            var tm = go.AddComponent<TextMesh>();
            tm.anchor = da;
            tm.fontSize = 72;
            tm.characterSize = alta * 10f / 72f;
            tm.lineSpacing = 0.9f;
            tm.color = new Color32(38, 52, 104, 255);
            if (s_penna != null)
            {
                tm.font = s_font;
                go.GetComponent<MeshRenderer>().sharedMaterial = s_penna;
            }
            return tm;
        }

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
            m_nomi = Scritta("nomi", s_quaderno.p + su + alto * 0.046f - destra * 0.066f, 0.027f, TextAnchor.UpperLeft);
            m_punteggio = Scritta("punti", s_quaderno.p + su + alto * 0.046f + destra * 0.062f, 0.027f, TextAnchor.UpperRight);
            var valori = Scritta("valori", s_quaderno.p + su - alto * 0.044f - destra * 0.066f, 0.0145f, TextAnchor.LowerLeft);
            valori.text = "asso 11   tre 10   re 4\ncavallo 3   fante 2";
        }

        // ------------------------------------------------------------------ posti

        /// <summary>Una cosa piatta sul tavolo; gradi in senso orario visti da sopra, 0 = il lato alto lontano da chi gioca.</summary>
        static Posto Piatta(float x, float z, float gradi, float alta = 0.001f, bool coperta = false) =>
            new Posto(new Vector3(x, Piano + alta, z), Quaternion.Euler(0f, gradi, 0f) * Quaternion.LookRotation(coperta ? Vector3.down : Vector3.up, Vector3.forward));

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

        static void Metti(Transform t, Posto a) { t.localPosition = a.p; t.localRotation = a.q; }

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

        // ------------------------------------------------------------------ movimenti

        static float Dolce(float t) => t * t * (3f - 2f * t);

        void Vola(Transform cosa, Posto a, float dura, float arco, System.Action arriva = null)
        {
            for (int i = m_voli.Count - 1; i >= 0; i--) if (m_voli[i].cosa == cosa) m_voli.RemoveAt(i);
            m_voli.Add(new Volo { cosa = cosa, da = new Posto(cosa.localPosition, cosa.localRotation), a = a, dura = Mathf.Max(0.01f, dura), arco = arco, arriva = arriva });
        }

        void MuoviVoli(float dt)
        {
            for (int i = m_voli.Count - 1; i >= 0; i--)
            {
                var v = m_voli[i];
                v.t = Mathf.Min(1f, v.t + dt / v.dura);
                float k = Dolce(v.t);
                v.cosa.localPosition = Vector3.Lerp(v.da.p, v.a.p, k) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * v.arco);
                v.cosa.localRotation = Quaternion.Slerp(v.da.q, v.a.q, k);
                if (v.t < 1f) continue;
                m_voli.RemoveAt(i);
                v.arriva?.Invoke();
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
        float m_lato = 1f, m_vicinoPrima, m_campoPrima, m_campo, m_stacco;
        Vector3 m_camera, m_punto;
        Camera m_cam;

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
