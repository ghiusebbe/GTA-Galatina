using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Da che parte arrivano i colpi: largo attorno al mirino un arco con la punta verso chi ha sparato, rosso se l'ha preso chi gioca, ambra se l'ha
    /// preso il mezzo; e i bordi dello schermo diventano rossi da quel lato. Li segnala <see cref="Ped.Colpito"/>. Le due immagini, colpo.png
    /// e dolore.png, le fa Tools/genera_hud.py colpi.
    /// </summary>
    public partial class MissionHUD
    {
        struct Colpo
        {
            public Vector3 da;                      // il punto da cui è partito: l'arco lo segue mentre ci si gira o si corre
            public float gradi;                     // la rotta verso quel punto, dal nord
            public float fino, rossoFino, botta;    // fino a quando si vede, e fino a quando è rosso; quando ha dato l'ultimo scatto
            public float forza;
        }

        const float DuraColpo = 1.6f, Vicini = 58f;                 // due archi più vicini di così si toccano: diventano uno
        const float LargoColpo = 176f, AltoColpo = 88f;             // una casella di colpo.png, in misure di Hud.U
        const float OpacoColpo = 0.4f;                              // sbiadito: si nota con la coda dell'occhio e lascia vedere dietro
        const float GiroLargo = 430f, GiroAlto = 285f;              // girano su un'ellisse, larga come lo schermo: lontani dal centro da ogni parte
        static readonly float[] s_giri = { 1f, 0.92f, 1.08f, 0.84f, 0.74f, 0.62f, 0.5f };      // se lì c'è già qualcosa, quanto più vicino o lontano: il primo libero

        readonly Colpo[] m_colpi = new Colpo[4];
        readonly Vector2[] m_colpiPosti = new Vector2[4];
        Rect m_mirinoJet;                           // il mirino del jet si muove sullo schermo: gli archi ci girano attorno
        float m_dolore, m_doloreIl = -10f, m_feritoIl = -10f;
        Vector3 m_feritoDa;
        bool m_doloreVerso;

        static float RottaBussola(Vector3 da, Vector3 a) => Mathf.Atan2(a.x - da.x, a.z - da.z) * Mathf.Rad2Deg;

        void SegnaColpo(float quanto, Vector3 da, bool mezzo)
        {
            var me = Ped.Instance;
            if (me == null || me.IsDead) return;
            if (!mezzo) { m_feritoIl = Time.time; m_feritoDa = da; }
            Vector3 v = da - me.transform.position;
            if (v.x * v.x + v.z * v.z < 0.1f) return;       // scoppiato sotto i piedi: non viene da nessuna parte
            float gradi = RottaBussola(me.transform.position, da);

            // quello che c'è già da quella parte, se no il primo libero o il più vecchio
            int quale = 0;
            bool acceso = false;
            for (int i = 0; i < m_colpi.Length; i++)
            {
                if (Time.time < m_colpi[i].fino && Mathf.Abs(Mathf.DeltaAngle(m_colpi[i].gradi, gradi)) < Vicini) { quale = i; acceso = true; break; }
                if (m_colpi[i].fino < m_colpi[quale].fino) quale = i;
            }
            ref var c = ref m_colpi[quale];
            if (!acceso) c = new Colpo { gradi = gradi, botta = -10f };
            c.da = da;
            c.fino = Time.time + DuraColpo;
            if (!mezzo) c.rossoFino = c.fino;
            c.forza = Mathf.Max(c.forza, Mathf.Clamp01(quanto / 45f));
            if (Time.time - c.botta > 0.3f) c.botta = Time.time;       // sotto una raffica non deve tremare
        }

        /// <summary>Quanta vita ha perso dall'ultimo fotogramma: vale anche per una caduta, che non arriva da nessuna parte.</summary>
        void GuardaVita(Ped ped)
        {
            float persa = m_lastPlayerHp - ped.Health;
            if (m_lastPlayerHp >= 0f && persa > 0.5f)
            {
                m_dolore = Mathf.Max(Dolore, Mathf.Lerp(0.5f, 0.9f, persa / 40f));
                m_doloreIl = Time.time;
                m_doloreVerso = Time.time - m_feritoIl < 0.1f;
            }
            m_lastPlayerHp = ped.Health;
            if (!ped.IsDead) return;
            for (int i = 0; i < m_colpi.Length; i++) m_colpi[i].fino = 0f;
        }

        /// <summary>Quanto sono rossi i bordi, da 1 a 0.</summary>
        float Dolore => m_dolore * Mathf.Clamp01(1f - (Time.time - m_doloreIl) / 0.6f);

        void DisegnaDolore(Ped me, float W, float H)
        {
            float a = Dolore;
            var bordo = a > 0f && Hud.Adesso ? Hud.Immagine("dolore") : null;
            if (bordo == null) return;
            var r = new Rect(0f, 0f, W, H);
            if (m_doloreVerso && me != null)
            {
                // più grande dello schermo e spostata: si vede il lato da cui è arrivato il colpo, l'altro resta fuori
                float rad = Rotta(me.transform.position, m_feritoDa).gradi * Mathf.Deg2Rad;
                r = new Rect(-0.12f * W * (1f + Mathf.Sin(rad)), -0.12f * H * (1f - Mathf.Cos(rad)), 1.24f * W, 1.24f * H);
            }
            GUI.color = new Color(1f, 1f, 1f, a);
            GUI.DrawTexture(r, bordo);
            GUI.color = Color.white;
        }

        /// <summary>Per ultimi: girano attorno a quello che c'è già in mezzo allo schermo, e se non c'è posto resta il bordo rosso.</summary>
        void DisegnaColpi(Ped me, float W, float H, float u)
        {
            if (!Hud.Adesso || me == null || me.IsDead) return;
            var cam = Camera.main;
            var foglio = Hud.Immagine("colpo");
            if (cam == null || foglio == null) return;
            Vector3 davanti = cam.transform.forward;
            float visuale = Mathf.Atan2(davanti.x, davanti.z) * Mathf.Rad2Deg, lento = 1f - Mathf.Exp(-18f * Time.deltaTime);
            var centro = new Vector2(W * 0.5f, H * 0.5f);
            var m0 = GUI.matrix;
            int fatti = 0, visti = 0;
            // dal più nuovo: se due finiscono vicini mentre si corre, resta quello
            for (int giro = 0; giro < m_colpi.Length; giro++)
            {
                int n = -1;
                for (int i = 0; i < m_colpi.Length; i++)
                    if ((visti >> i & 1) == 0 && m_colpi[i].fino > Time.time && (n < 0 || m_colpi[i].fino > m_colpi[n].fino)) n = i;
                if (n < 0) break;
                ref var c = ref m_colpi[n];
                visti |= 1 << n;
                c.gradi = Mathf.LerpAngle(c.gradi, RottaBussola(me.transform.position, c.da), lento);
                float gradi = c.gradi - visuale, rad = gradi * Mathf.Deg2Rad, sen = Mathf.Sin(rad), cos = Mathf.Cos(rad);
                float k = u * Mathf.Lerp(0.88f, 1.12f, c.forza) * (1f + 0.22f * Mathf.Clamp01(1f - (Time.time - c.botta) / 0.14f));
                // quanto è larga e alta la figura girata, senza l'alone
                float mx = (Mathf.Abs(cos) * 78f + Mathf.Abs(sen) * 28f) * k, my = (Mathf.Abs(sen) * 78f + Mathf.Abs(cos) * 28f) * k;
                float largo = Mathf.Min(GiroLargo * u, W * 0.33f), alto = GiroAlto * u;
                float ellisse = largo * alto / Mathf.Sqrt(alto * alto * sen * sen + largo * largo * cos * cos);
                for (int g = 0; g < s_giri.Length; g++)
                {
                    float giroU = s_giri[g] * ellisse;
                    var p = new Vector2(centro.x + sen * giroU, centro.y - cos * giroU);
                    var posto = new Rect(p.x - mx, p.y - my, 2f * mx, 2f * my);
                    if (posto.x < 0f || posto.y < 0f || posto.xMax > W || posto.yMax > H) continue;
                    if (!Hud.Libero(posto, Hud.Posto.Colpo) || (me.IsInPlane && posto.Overlaps(m_mirinoJet)) || Tocca(p, fatti, 146f * k)) continue;
                    if (Hud.Occupa(Hud.Posto.Colpo + n, posto))
                    {
                        m_colpiPosti[fatti++] = p;
                        GUIUtility.RotateAroundPivot(gradi, centro);
                        GUI.color = new Color(1f, 1f, 1f, OpacoColpo * Mathf.Clamp01((c.fino - Time.time) / 0.7f));
                        GUI.DrawTextureWithTexCoords(new Rect(centro.x - LargoColpo * 0.5f * k, centro.y - giroU - AltoColpo * 0.5f * k, LargoColpo * k, AltoColpo * k),
                            foglio, new Rect(Time.time < c.rossoFino ? 0f : 0.5f, 0f, 0.5f, 1f));
                        GUI.matrix = m0;
                    }
                    break;
                }
            }
            GUI.color = Color.white;
        }

        bool Tocca(Vector2 p, int quanti, float distanza)
        {
            for (int i = 0; i < quanti; i++) if ((m_colpiPosti[i] - p).sqrMagnitude < distanza * distanza) return true;
            return false;
        }
    }
}
