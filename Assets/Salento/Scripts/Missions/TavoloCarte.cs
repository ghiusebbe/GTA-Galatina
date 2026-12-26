using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello che hanno in comune i giochi di carte al tavolo (briscola, patrunu): le quaranta carte e le banconote, i posti sul
    /// piano e le cose che si spostano da un posto all'altro. Le misure sono in metri dal centro del tavolo, a terra; chi gioca sta
    /// dalla parte delle z negative. Le figure vengono tutte da Resources/Salento/Carte/carte.png (Tools/genera_carte.py): un materiale solo.
    /// Le mani che muovono le carte sono in TavoloCarte.Mani.cs.
    /// </summary>
    public abstract partial class TavoloCarte : GiocoSeduto
    {
        protected const float Piano = 0.756f, Largo = 0.064f, Alto = 0.1057f, Spesso = 0.00045f;
        const int Foglio = 2048;

        /// <summary>Un posto sul tavolo: dove sta la carta, com'è girata (z = la faccia, y = il lato alto della figura).</summary>
        protected struct Posto { public Vector3 p; public Quaternion q; public Posto(Vector3 p, Quaternion q) { this.p = p; this.q = q; } }

        class Volo { public Transform cosa; public Posto da, a; public float t, dura, arco; public System.Action arriva; public Moto moto; }

        /// <summary>Come va una cosa che si sposta: parte e si ferma piano, prende velocità e basta, o rallenta strisciando.</summary>
        protected enum Moto { Dolce, Parte, Frena }

        protected Transform m_radice;                       // il tavolo in cui si gioca, o il più vicino
        protected readonly Transform[] m_carte = new Transform[40];
        readonly List<Volo> m_voli = new List<Volo>();
        protected static Mesh[] s_facce, s_banconote;
        protected static Mesh s_mazzo, s_pagina;
        protected static Material s_mat, s_penna;
        protected static Font s_font;
        protected static readonly int[] s_tagli = { 5, 10, 20, 50, 100 };

        // ------------------------------------------------------------------ forme

        static readonly Vector2[] s_posti = { new Vector2(216f, 1348f), new Vector2(824f, 1348f), new Vector2(1432f, 1348f), new Vector2(780f, 1687f), new Vector2(1388f, 1687f) };       // le banconote: POSTI in Tools/genera_carte.py
        static Rect Uv(float x, float y, float w, float h) => new Rect(x / Foglio, 1f - (y + h) / Foglio, w / Foglio, h / Foglio);

        /// <summary>Un cartoncino con gli angoli tondi, faccia verso z e rovescio dietro.</summary>
        protected static Mesh Cartoncino(string nome, float w, float h, float raggio, Rect davanti, Rect dietro)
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
        protected static Mesh Mazzetto(Rect sopra, Rect lati)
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

        protected static bool Prepara()
        {
            if (s_mat != null && s_facce != null) return true;
            var tex = Resources.Load<Texture2D>("Salento/Carte/carte");
            if (tex == null) return false;
            s_mat = SalentoWorld.Instance.Materials.Get("carte_da_gioco", Color.white, 0.18f, tex);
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
            if (s_font != null && sh != null) s_penna = new Material(sh) { mainTexture = s_font.material.mainTexture, name = "penna_quaderno" };
            return true;
        }

        protected Transform Oggetto(string nome, Mesh mesh)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(m_radice, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = s_mat;
            go.SetActive(false);
            return go.transform;
        }

        /// <summary>Una scritta a mano (penna o gesso) su un foglio o una lavagna.</summary>
        protected TextMesh Scritta(string nome, Vector3 dove, Quaternion giro, float alta, TextAnchor da, Color colore)
        {
            var go = new GameObject(nome);
            go.transform.SetParent(m_radice, false);
            go.transform.localPosition = dove;
            go.transform.localRotation = giro;
            var tm = go.AddComponent<TextMesh>();
            tm.anchor = da;
            tm.fontSize = 72;
            tm.characterSize = alta * 10f / 72f;
            tm.lineSpacing = 0.9f;
            tm.color = colore;
            if (s_penna != null)
            {
                tm.font = s_font;
                go.GetComponent<MeshRenderer>().sharedMaterial = s_penna;
            }
            return tm;
        }

        protected static void Ingombro(Transform t, Vector3 centro, Vector3 misura)
        {
            var b = t.gameObject.AddComponent<BoxCollider>();
            b.center = centro;
            b.size = misura;
        }

        // ------------------------------------------------------------------ posti

        /// <summary>Una cosa piatta sul tavolo; gradi in senso orario visti da sopra, 0 = il lato alto lontano da chi gioca.</summary>
        protected static Posto Piatta(float x, float z, float gradi, float alta = 0.001f, bool coperta = false) =>
            new Posto(new Vector3(x, Piano + alta, z), Quaternion.Euler(0f, gradi, 0f) * Quaternion.LookRotation(coperta ? Vector3.down : Vector3.up, Vector3.forward));

        protected static void Metti(Transform t, Posto a) { t.localPosition = a.p; t.localRotation = a.q; }

        protected Vector3 Mondo(Vector3 p) => m_radice.TransformPoint(p);

        // ------------------------------------------------------------------ la visuale

        protected float m_campo;
        float m_giu, m_volta, m_giuVa, m_voltaVa, m_campoVa;

        /// <summary>
        /// Dove guarda chi gioca: gradi in giù e di lato, dal suo posto, e il campo. Ci si gira come si gira una testa, che parte piano e
        /// arriva piano. 'stacca' = subito.
        /// </summary>
        protected Quaternion Sguardo(float giu, float lato, float campo, float svelto, bool stacca, float dt)
        {
            if (stacca) { m_giu = giu; m_volta = lato; m_campo = campo; m_giuVa = m_voltaVa = m_campoVa = 0f; }
            m_giu = PosaCarte.Insegue(m_giu, giu, ref m_giuVa, svelto, dt);
            m_volta = PosaCarte.Insegue(m_volta, lato, ref m_voltaVa, svelto, dt);
            m_campo = PosaCarte.Insegue(m_campo, campo, ref m_campoVa, svelto, dt);
            return m_radice.rotation * Quaternion.Euler(m_giu, m_volta, 0f);
        }

        // ------------------------------------------------------------------ movimenti

        protected bool InVolo => m_voli.Count > 0 || m_viaggi.Count > 0;
        protected void FermaVoli() { m_voli.Clear(); m_viaggi.Clear(); }
        protected IEnumerator FineVoli() { while (InVolo) yield return null; }

        protected static float Dolce(float t) => t * t * (3f - 2f * t);

        protected void Vola(Transform cosa, Posto a, float dura, float arco, System.Action arriva = null, Moto moto = Moto.Dolce)
        {
            for (int i = m_voli.Count - 1; i >= 0; i--) if (m_voli[i].cosa == cosa) m_voli.RemoveAt(i);
            m_voli.Add(new Volo { cosa = cosa, da = new Posto(cosa.localPosition, cosa.localRotation), a = a, dura = Mathf.Max(0.01f, dura * Calma), arco = arco, arriva = arriva, moto = moto });
        }

        protected void MuoviVoli(float dt)
        {
            MuoviViaggi(dt);
            for (int i = m_voli.Count - 1; i >= 0; i--)
            {
                var v = m_voli[i];
                v.t = Mathf.Min(1f, v.t + dt * m_fretta / v.dura);
                float k = v.moto == Moto.Parte ? v.t * v.t : v.moto == Moto.Frena ? 1f - (1f - v.t) * (1f - v.t) : Dolce(v.t);
                v.cosa.localPosition = Vector3.Lerp(v.da.p, v.a.p, k) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * v.arco);
                v.cosa.localRotation = Quaternion.Slerp(v.da.q, v.a.q, k);
                if (v.t < 1f) continue;
                m_voli.RemoveAt(i);
                v.arriva?.Invoke();
            }
        }
    }
}
