using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello che si vede al tavolo del patrunu: i bicchieri, il rsulu, il piatto, la lavagna coi nomi, e le inquadrature. Le misure sono in
    /// metri dal centro del tavolo, a terra; chi gioca sta dalla parte delle z negative e gli altri tre sugli altri lati: ogni posto si
    /// scrive come se fosse quello di chi gioca, e Da(k, ...) lo gira dalla parte di k. I modelli li fa Tools/modelli/tavolo_patrunu.py.
    /// </summary>
    public partial class TavoloPatrunu
    {
        const float Sedile = 0.69f;

        readonly Transform[] m_vetri = new Transform[Bicchieri], m_vino = new Transform[Bicchieri], m_soldi = new Transform[Posti];
        Transform m_rsulu, m_filo;
        TextMesh m_titolo, m_sotto, m_piatto;
        readonly TextMesh[] m_nomi = new TextMesh[Posti], m_punti = new TextMesh[Posti], m_segni = new TextMesh[Posti];
        int m_banco;                               // da che parte stanno rsulu e soldi: chi comanda adesso

        // ------------------------------------------------------------------ gli oggetti

        void Costruisci(Tavolo t)
        {
            Dove(t, out var p, out var giro);
            p = SalentoWorld.Instance.FindFreeSpot(p, 1.2f, 14f);
            var r = t.radice = new GameObject("tavolo_patrunu").transform;
            r.SetPositionAndRotation(p, Quaternion.Euler(0f, giro.eulerAngles.y + t.gira, 0f));
            var lib = OsmTownBuilder.Lib(SalentoWorld.Instance.Materials);
            lib?.CreaOggetto("tavolo_patrunu", r);
            var lavagna = lib?.CreaOggetto("lavagnetta", r);
            if (lavagna.HasValue) Metti(lavagna.Value.oggetto, s_lavagna);
            Ingombro(r, new Vector3(0f, 0.38f, 0f), new Vector3(0.9f, 0.76f, 0.9f));
            for (int k = 0; k < Posti; k++)
                Ingombro(r, Da(k, new Vector3(0f, 0.45f, -Sedile - 0.05f)), new Vector3(0.44f, 0.9f, 0.44f));
            Ingombro(r, s_lavagna.p + new Vector3(0f, 0.75f, 0f), new Vector3(0.75f, 1.5f, 0.6f));
        }

        void Apparecchia()
        {
            for (int i = 0; i < 40; i++) m_carte[i] = Oggetto("carta", s_facce[i]);
            m_mazzo = Oggetto("mazzo", s_mazzo);
            m_mezzo = Oggetto("mazzo", s_mazzo);
            for (int i = 0; i < Posti; i++) m_soldi[i] = Oggetto("soldi", s_banconote[0]);
            var mats = SalentoWorld.Instance.Materials;
            var lib = OsmTownBuilder.Lib(mats);
            // il vetro delle finestre è azzurro e quasi pieno: qui ci si deve vedere il vino attraverso
            var vetro = mats.Get("vetro_bicchiere", new Color(0.80f, 0.86f, 0.84f), 0.95f, null, 0.2f);
            Mesh forma = null;
            Material rosso = null;
            for (int b = 0; b < Bicchieri; b++)
            {
                var g = lib?.CreaOggetto("bicchiere_mieru", m_radice);
                m_vetri[b] = g.HasValue ? g.Value.oggetto : new GameObject("bicchiere").transform;
                m_vetri[b].SetParent(m_radice, false);
                foreach (var r in m_vetri[b].GetComponentsInChildren<MeshRenderer>())
                {
                    if (r.name.Contains("mieru"))
                    {
                        m_vino[b] = r.transform;
                        forma = r.GetComponent<MeshFilter>().sharedMesh;
                        rosso = r.sharedMaterial;
                    }
                    else if (!r.name.Contains("orlo")) r.sharedMaterial = vetro;
                }
            }
            var o = lib?.CreaOggetto("rsulu", m_radice);
            m_rsulu = o.HasValue ? o.Value.oggetto : new GameObject("rsulu").transform;
            m_rsulu.SetParent(m_radice, false);
            m_filo = Oggetto("filo", forma);
            if (rosso != null) m_filo.GetComponent<MeshRenderer>().sharedMaterial = rosso;

            Color gesso = new Color(0.93f, 0.92f, 0.86f);
            m_titolo = Gesso("titolo", 0.335f, 1.355f, 0.115f, TextAnchor.MiddleLeft, new Color(0.98f, 0.80f, 0.36f));
            m_sotto = Gesso("mano", -0.335f, 1.355f, 0.062f, TextAnchor.MiddleRight, gesso);
            for (int k = 0; k < Posti; k++)
            {
                float y = 1.195f - k * 0.15f;
                m_nomi[k] = Gesso("nome", 0.335f, y, 0.09f, TextAnchor.MiddleLeft, gesso);
                m_punti[k] = Gesso("punti", -0.085f, y, 0.09f, TextAnchor.MiddleRight, gesso);
                m_segni[k] = Gesso("segni", -0.13f, y, 0.09f, TextAnchor.MiddleLeft, gesso);
            }
            m_piatto = Gesso("piatto", 0.335f, 0.56f, 0.068f, TextAnchor.MiddleLeft, gesso);
            InOrdine();
        }

        /// <summary>Il tavolo com'è quando nessuno gioca: bicchieri pieni in mezzo, il rsulu, il mazzo.</summary>
        void InOrdine()
        {
            FermaVoli();
            for (int i = 0; i < 40; i++) m_carte[i].gameObject.SetActive(false);
            for (int i = 0; i < Posti; i++) m_soldi[i].gameObject.SetActive(false);
            for (int b = 0; b < Bicchieri; b++) { Metti(m_vetri[b], AlCentro(b)); Riempi(b, m_seduto ? 0f : 1f); }
            m_filo.gameObject.SetActive(false);
            m_banco = 2;
            Metti(m_rsulu, Brocca(m_banco));
            for (int k = 0; k < Posti; k++) { m_sue[k].Clear(); m_stese[k] = 0; }
            Pila(m_mezzo, 0);
            System.Array.Clear(m_dorme, 0, Posti);
            m_mazzoDi = m_mazziere;
            MazzoDavanti(m_mazzoDi);
            m_siDanno = false;
            m_fretta = 1f;
            m_storto = 0f;
            Lavagna(null);
        }

        // ------------------------------------------------------------------ posti

        static Quaternion Verso(int k) => Quaternion.Euler(0f, -90f * k, 0f);
        static Vector3 Da(int k, Vector3 p) => Verso(k) * p;
        static Posto Da(int k, Posto a) => new Posto(Verso(k) * a.p, Verso(k) * a.q);
        static Posto InPiano(float x, float z, float gradi = 0f) => new Posto(new Vector3(x, Piano, z), Quaternion.Euler(0f, gradi, 0f));

        static Posto AlCentro(int b) => InPiano(b % 2 == 0 ? -0.05f : 0.05f, b < 2 ? -0.05f : 0.05f, b * 40f);
        // visti da chi porge, il posto per sé, per chi ha a destra, di fronte e a sinistra: la mano ci arriva senza passare fra gli altri bicchieri
        static readonly Vector2[] s_offerti = { new Vector2(0.086f, -0.115f), new Vector2(0.112f, -0.020f), new Vector2(0.098f, 0.110f), new Vector2(-0.112f, -0.095f) };
        /// <summary>Il bicchiere che k offre ad a: davanti alle sue carte, dove lo prende se tocca a lui berlo.</summary>
        static Posto Offerto(int k, int a) { Vector2 p = s_offerti[(a - k + Posti) % Posti]; return Da(k, InPiano(p.x, p.y)); }
        /// <summary>Lo stesso, tenuto alzato verso di lui mentre il giocatore decide.</summary>
        static Posto Porto(int a) { Posto p = Offerto(0, a); p.p += Vector3.up * 0.1f; return p; }

        readonly bool[] m_preso = new bool[Bicchieri];
        /// <summary>Il bicchiere ancora pieno più a portata della destra di k: gli altri non gli stanno fra le dita.</summary>
        int Comodo(int k)
        {
            int meglio = 0;
            float punti = float.NegativeInfinity;
            for (int b = 0; b < Bicchieri; b++)
            {
                float p = Vector3.Dot(AlCentro(b).p, Verso(k) * new Vector3(1f, 0f, -0.9f));
                if (!m_preso[b] && p > punti) { punti = p; meglio = b; }
            }
            return meglio;
        }

        static Posto InAlto(Vector3 p, Quaternion q) { p.y = Mathf.Max(p.y, Piano + 0.1f); return new Posto(p, q); }
        /// <summary>La strada di un bicchiere che passa sopra agli altri.</summary>
        static Posto[] Scavalca(Posto da, Posto a) => new[]
        {
            InAlto(Vector3.Lerp(da.p, a.p, 0.1f), Quaternion.Slerp(da.q, a.q, 0.1f)), InAlto(Vector3.Lerp(da.p, a.p, 0.75f), Quaternion.Slerp(da.q, a.q, 0.75f)), a
        };
        static Posto Brocca(int k) => Da(k, InPiano(0.335f, -0.325f, 180f));      // col manico verso di lui
        /// <summary>Dov'è il piatto quando comanda k: l'altro angolo dalla sua parte.</summary>
        static Posto Soldi(int k, int i) => Da(k, Piatta(-0.335f + i * 0.012f, -0.335f + i * 0.008f, -30f + i * 24f, 0.001f + i * 0.0008f));
        /// <summary>La primiera stesa: quattro carte che si coprono a metà, girate verso chi le ha calate.</summary>
        Posto InFila(int k, int i)
        {
            bool stretta = DormeASinistra(k) || DormeADestra(k);      // allora sta fra le sue mani, più vicina a lui
            return Da(k, Piatta((stretta ? -0.0615f : -0.106f) + i * 0.041f, stretta ? -0.306f : -0.198f, 0f, 0.001f + i * 0.0012f));
        }

        // chi gioca tiene le carte basse sotto gli occhi, gli altri dritte davanti al petto; il perno è lontano, se no dieci carte fanno una ruota
        static readonly Vector3[] s_ventaglio = { new Vector3(-0.045f, 0.94f, -0.405f), new Vector3(-0.035f, 0.965f, -0.405f) };
        static readonly Vector3[] s_faccia = { new Vector3(0.04f, 0.80f, -0.60f).normalized, new Vector3(0.10f, 0.42f, -0.90f).normalized };
        const float GradiCarta = 9.5f, Perno = 0.11f, Alzata = 0.035f;

        static Vector3 SuVentaglio(int chi) => Vector3.ProjectOnPlane(Vector3.up * 0.35f + Vector3.forward * (chi == 0 ? 1f : 0.2f), s_faccia[chi]).normalized;

        protected override Posto InMano(int k, int i, int n, float alza, float apre = 1f)
        {
            int t = k == 0 ? 0 : 1;
            Vector3 f = s_faccia[t], su = SuVentaglio(t);
            Vector3 verso = Quaternion.AngleAxis((i - (n - 1) * 0.5f) * GradiCarta * apre, -f) * su;
            return Da(k, new Posto(s_ventaglio[t] - su * Perno + verso * (Perno + Alto * 0.42f + alza * Alzata) + f * (i * 0.0011f), Quaternion.LookRotation(f, verso)));
        }

        protected override Vector3 Pugno => new Vector3(-0.045f, 0.858f, -0.385f);

        protected override void Ventaglio(int k, out Vector3 dove, out Vector3 su, out Vector3 faccia)
        {
            int t = k == 0 ? 0 : 1;
            dove = s_ventaglio[t];
            su = SuVentaglio(t);
            faccia = s_faccia[t];
        }

        /// <summary>Più o meno la faccia di chi sta al posto k: dove si guarda per guardare lui.</summary>
        Vector3 Faccia(int k) => Mondo(Da(k, new Vector3(0f, 1.24f, -0.53f)));

        // ------------------------------------------------------------------ bicchieri e rsulu

        /// <summary>Quanto vino c'è nel bicchiere, da 0 a 1: la forma si schiaccia verso il fondo.</summary>
        void Riempi(int b, float quanto)
        {
            var v = m_vino[b];
            if (v == null) return;
            v.gameObject.SetActive(quanto > 0.02f);
            v.localScale = new Vector3(1f, quanto, 1f);
            v.localPosition = new Vector3(0f, 0.012f * (1f - quanto), 0f);
        }

        /// <summary>Dove la mano stringe il bicchiere, e dove il manico del rsulu.</summary>
        static Posto Vetro(Transform b) => new Posto(b.position + b.up * 0.047f, b.rotation);
        Posto Manico() => new Posto(m_rsulu.TransformPoint(new Vector3(0f, 0.168f, 0.106f)), m_rsulu.rotation);

        static readonly Vector3 s_becco = new Vector3(0f, 0.240f, -0.080f);
        Vector3 Becco => m_radice.InverseTransformPoint(m_rsulu.TransformPoint(s_becco));

        /// <summary>Il rsulu in mano a k, col becco sopra al bicchiere che sta in 'dove' e piegato di 'gradi' verso la sua sinistra: per versare basta voltare il polso.</summary>
        static Posto Versando(int k, Vector3 dove, float gradi)
        {
            Quaternion q = Verso(k) * Quaternion.Euler(0f, -70f, 0f) * Quaternion.AngleAxis(gradi, Vector3.right) * Quaternion.Euler(0f, 180f, 0f);
            return new Posto(dove + Vector3.up * 0.135f - q * s_becco, q);
        }

        /// <summary>Il filo di vino dal becco al bicchiere.</summary>
        void Filo(Vector3 dove, Vector3 becco)
        {
            float sotto = dove.y + 0.02f;
            m_filo.gameObject.SetActive(true);
            m_filo.localScale = new Vector3(0.14f, (becco.y - sotto) / 0.06f, 0.14f);
            m_filo.localPosition = new Vector3(dove.x, sotto - 0.012f * m_filo.localScale.y, dove.z);
            m_filo.localRotation = Quaternion.identity;
        }

        /// <summary>Il bicchiere fra il tavolo (k = 0) e le labbra di chi beve (k = 1), piegato verso di lui.</summary>
        static void AllaBocca(Transform vetro, PosaCarte p, Posto da, float k, float gradi)
        {
            Quaternion verso = Quaternion.LookRotation(p.transform.forward) * Quaternion.AngleAxis(-gradi, Vector3.right);
            Vector3 bocca = p.Bocca - verso * new Vector3(0f, 0.088f, -0.037f);
            vetro.SetPositionAndRotation(Vector3.Lerp(da.p, bocca, k) + Vector3.up * (Mathf.Sin(k * Mathf.PI) * 0.03f), Quaternion.Slerp(da.q, verso, Mathf.Clamp01(k * 1.5f)));
            Segue(p, Vetro(vetro));
        }

        // ------------------------------------------------------------------ soldi, lavagna

        void MostraSoldi(int taglio)
        {
            for (int i = 0; i < Posti; i++)
            {
                m_soldi[i].GetComponent<MeshFilter>().sharedMesh = s_banconote[taglio];
                Metti(m_soldi[i], Soldi(m_banco, i));
                m_soldi[i].gameObject.SetActive(true);
            }
            m_piatto.text = $"piatto {s_tagli[taglio] * Posti} euro";
        }

        /// <summary>Comanda k: il rsulu e il piatto passano dalla sua parte.</summary>
        void Cede(int k)
        {
            if (k == m_banco) return;
            m_banco = k;
            Vola(m_rsulu, Brocca(k), 0.7f, 0.05f, () => SalentoAudio.PlayUi("tocco"));
            for (int i = 0; i < Posti; i++) Vola(m_soldi[i], Soldi(k, i), 0.55f + i * 0.05f, 0.03f);
        }

        // la lavagna sta fra chi è a sinistra e chi è di fronte, girata verso chi gioca
        static readonly Posto s_lavagna = new Posto(new Vector3(-0.86f, 0f, 1.48f), Quaternion.Euler(0f, 157f, 0f));

        /// <summary>Una scritta sul nero della lavagna: x dal centro (positivo = a sinistra di chi legge), y l'altezza.</summary>
        TextMesh Gesso(string nome, float x, float y, float alta, TextAnchor da, Color colore)
        {
            float k = Mathf.InverseLerp(0.326f, 1.436f, y);
            Vector3 su = new Vector3(0f, 1.11f, -0.235f).normalized, fuori = Vector3.Cross(Vector3.right, su).normalized;
            Vector3 p = new Vector3(x, y, Mathf.Lerp(0.298f, 0.062f, k)) + fuori * 0.006f;
            return Scritta(nome, s_lavagna.p + s_lavagna.q * p, s_lavagna.q * Quaternion.LookRotation(-fuori, su), alta, da, colore);
        }

        static readonly Color s_gesso = new Color(0.93f, 0.92f, 0.86f), s_capo = new Color(1f, 0.80f, 0.30f), s_sutta = new Color(0.55f, 0.82f, 0.95f), s_spento = new Color(0.50f, 0.52f, 0.50f);

        /// <summary>I nomi, le primiere e una tacca per bicchiere: in giallo il patrunu, in azzurro il sutta. Senza partita, l'invito a giocare.</summary>
        void Lavagna(Patrunu g, bool nuova = false)
        {
            m_titolo.text = "Patrunu";
            m_sotto.text = g != null ? $"mano {g.Mano} di {Patrunu.Mani}" : "";
            if (g == null) m_piatto.text = "da 5 a 100 euro";
            for (int k = 0; k < Posti; k++)
            {
                if (g == null)
                {
                    m_nomi[k].text = k == 0 ? "carte e mieru" : k == 1 ? "ci nu bbive" : k == 2 ? "resta all'urmu" : "";
                    m_nomi[k].color = s_gesso;
                    m_punti[k].text = m_segni[k].text = "";
                    continue;
                }
                // dall'alto in basso come si vedono da sinistra a destra, e per ultimo chi gioca
                int chi = s_fila[k];
                m_nomi[k].text = chi == 0 ? Looks.PlayerName : m_chi[chi].nome;
                m_punti[k].text = nuova || g.Crollato(chi) ? "" : g.punti[chi].ToString();
                m_segni[k].text = g.Crollato(chi) ? "dorme" : Tacche(g.bevuti[chi]);
                m_nomi[k].color = m_punti[k].color = m_segni[k].color = g.Crollato(chi) ? s_spento : nuova ? s_gesso : chi == g.Capo ? s_capo : chi == g.Sutta ? s_sutta : s_gesso;
            }
        }

        static string Tacche(int n) => n <= 0 ? "" : n <= 7 ? "IIIIIII".Substring(0, n) : n.ToString();

        // ------------------------------------------------------------------ inquadrature

        enum Vista { Fianco, Mano, Mazzo, Carte, Tavolo, Gente, Beve, Lavagna }
        Vista m_vista;
        int m_verso;                               // chi si guarda mentre si tratta
        float m_lato = 1f, m_storto, m_indietro, m_indietroVa;
        bool m_stacco;

        void Inquadra(Vista v, bool subito = false)
        {
            if (subito || (v == Vista.Fianco) != (m_vista == Vista.Fianco)) m_stacco = true;      // da fuori agli occhi si stacca, non si vola
            m_vista = v;
            if (m_io != null) m_io.Testa(v == Vista.Fianco);
        }

        void MuoviCamera(float dt)
        {
            Vector3 dove;
            Quaternion giro;
            if (m_vista == Vista.Fianco)
            {
                dove = m_radice.TransformPoint(new Vector3(1.32f * m_lato, 1.95f, -1.62f));
                giro = Quaternion.LookRotation(m_radice.TransformPoint(new Vector3(-0.05f * m_lato, 0.86f, 0.06f)) - dove, Vector3.up);
                m_campo = 44f;
            }
            else
            {
                dove = m_io.Occhi;
                float giu = 47f, lato = 0f, campo = 50f;
                switch (m_vista)
                {
                    case Vista.Mano: giu = 52f; campo = 47f; break;
                    case Vista.Mazzo: giu = 57f; campo = 48f; break;
                    case Vista.Carte:
                        // tutto il tavolo, e le mani di chi dà le carte
                        giu = m_verso == 0 ? 45f : 38f; campo = 62f;
                        lato = m_verso == 1 ? 9f : m_verso == 3 ? -9f : 0f;
                        break;
                    case Vista.Gente:
                        // un passo indietro rispetto agli occhi: chi sta ai lati se no resta fuori
                        giu = 19f; campo = 60f;
                        lato = m_daMouse && m_puntatore ? 0f : m_verso == 1 ? 15f : m_verso == 3 ? -15f : 0f;
                        break;
                    case Vista.Beve: giu = 14f - 34f * m_io.Beve; campo = 58f; break;
                    case Vista.Lavagna:
                        Vector3 l = Quaternion.Inverse(m_radice.rotation) * (Mondo(s_lavagna.p + new Vector3(0f, 1.0f, 0f)) - dove);
                        lato = Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg;
                        giu = Mathf.Atan2(-l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg;
                        campo = 34f;
                        break;
                }
                float indietro = m_vista == Vista.Gente ? 0.1f : 0f;
                if (m_stacco) { m_indietro = indietro; m_indietroVa = 0f; }
                m_indietro = PosaCarte.Insegue(m_indietro, indietro, ref m_indietroVa, 5f, dt);
                dove -= m_radice.forward * m_indietro;
                giro = Sguardo(giu, lato, campo, 5f, m_stacco, dt) * Sbornia.Dondola * Quaternion.Euler(0f, 0f, m_storto * 55f);
            }
            m_stacco = false;
            m_cam.transform.SetPositionAndRotation(dove, giro);
            m_cam.fieldOfView = m_campo;
        }

        /// <summary>Quello che sta più vicino alla freccia del mouse, fra chi si può scegliere; in basso c'è chi gioca. -1 = nessuno.</summary>
        int SottoLaFreccia(Patrunu g)
        {
            Vector3 f = Input.mousePosition;
            if (f.y < Screen.height * 0.24f) return g.Puo(0) ? 0 : -1;
            int chi = -1;
            float vicino = Screen.height * 0.3f;
            for (int k = 1; k < Posti; k++)
            {
                if (!g.Puo(k)) continue;
                Vector3 s = m_cam.WorldToScreenPoint(Faccia(k) + Vector3.down * 0.15f);
                if (s.z <= 0f) continue;
                float d = new Vector2(s.x - f.x, (s.y - f.y) * 0.6f).magnitude;
                if (d < vicino) { vicino = d; chi = k; }
            }
            return chi;
        }

        /// <summary>Da dietro la spalla destra o la sinistra, dove non ci sono muri.</summary>
        void ScegliLato()
        {
            m_lato = 1f;
            Vector3 centro = m_radice.TransformPoint(new Vector3(0f, 1.5f, 0f));
            float Libero(float l)
            {
                Vector3 v = m_radice.TransformPoint(new Vector3(1.32f * l, 1.95f, -1.62f)) - centro;
                return Physics.SphereCast(centro, 0.12f, v.normalized, out var h, v.magnitude, ~0, QueryTriggerInteraction.Ignore) ? h.distance : 99f;
            }
            if (Libero(-1f) > Libero(1f) + 0.05f) m_lato = -1f;
        }
    }
}
