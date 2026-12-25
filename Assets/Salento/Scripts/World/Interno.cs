using System.Collections.Generic;
using System.Globalization;
using Salento.Core;
using Salento.Geo;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// Un locale in cui si entra a piedi dalla porta (campo "interno" del luogo in world.json): lampade, penombra quando la telecamera è
    /// dentro, gente che sta lì. La stanza e i muri li porta il modello 3D. Da lontano è tutto spento e non c'è nessuno.
    /// Un luogo grande può avere più stanze (la masseria): le lampade restano accese quattro alla volta, le più vicine.
    /// Dove si ordina e dove si gioca a briscola lo legge SalentoActivities con <see cref="Punto"/>.
    /// </summary>
    public class Interno : MonoBehaviour
    {
        const int Insieme = 4;              // lampade accese nello stesso momento: ognuna ridisegna il modello una volta
        const float Forza = 1.15f;
        const float Accese = 45f, Arriva = 40f, VaVia = 60f, Fuori = 70f;   // metri dal giocatore: lampade, gente che compare e che sparisce; dove si cerca un sosia

        class Posto
        {
            public int modello, riserva;
            public Vector3 dove;            // nelle coordinate del luogo
            public float giro;
            public bool seduto;
            public Ped ped;
            public SalentoWalker passante;
            public CapsuleCollider corpo;
            public float vita;
        }

        readonly List<Posto> m_posti = new List<Posto>();
        readonly List<Light> m_luci = new List<Light>();
        float[] m_lontano;                  // distanza di ogni lampada dal giocatore, all'ultimo controllo
        float m_soglia = -1f;               // accese quelle fino a questa distanza; -1 = tutte spente
        string[] m_vuoto;
        Vector3 m_centro;
        float m_prossimo;

        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        /// <summary>I numeri di "a,b,c": quelli che mancano o non si leggono restano 0.</summary>
        static float[] Numeri(string voce, int quanti)
        {
            var n = new float[quanti];
            if (string.IsNullOrEmpty(voce)) return n;
            string[] p = voce.Split(',');
            for (int i = 0; i < quanti && i < p.Length; i++) float.TryParse(p[i], NumberStyles.Float, Inv, out n[i]);
            return n;
        }

        /// <summary>Il pavimento in quel punto: quello della prima stanza che lo contiene.</summary>
        static float Pavimento(InternoData d, float x, float z)
        {
            string[] stanze = d.stanza.Split(';');
            foreach (string voce in stanze)
            {
                var s = Numeri(voce, 6);
                if (x >= s[0] && x <= s[1] && z >= s[2] && z <= s[3]) return s[4];
            }
            return Numeri(stanze[0], 6)[4];
        }

        /// <summary>Un punto della stanza ("x,z") nel mondo, alla quota del pavimento. Falso se il luogo non ha un interno o quel punto.</summary>
        public static bool Punto(SalentoWorld world, PoiData poi, string xz, out Vector3 dove)
        {
            dove = default;
            if (poi?.interno == null || string.IsNullOrEmpty(poi.interno.stanza) || string.IsNullOrEmpty(xz)) return false;
            if (!world.TryGetPoi(poi.id, out var p, out var r)) return false;
            var n = Numeri(xz, 2);
            dove = p + r * Quaternion.Euler(0f, poi.modelYaw, 0f) * new Vector3(n[0], 0f, n[1]);
            dove.y = p.y + Pavimento(poi.interno, n[0], n[1]);
            return true;
        }

        public static void Crea(Transform modello, InternoData dati)
        {
            if (!Application.isPlaying || dati == null || string.IsNullOrEmpty(dati.stanza)) return;
            var go = new GameObject("Interno");
            go.transform.SetParent(modello.parent, false);             // accanto al modello, non dentro: non ne eredita la scala
            go.transform.SetPositionAndRotation(modello.position, modello.rotation);
            go.AddComponent<Interno>().Prepara(dati);
        }

        void Prepara(InternoData d)
        {
            string[] stanze = d.stanza.Split(';');
            for (int i = 0; i < stanze.Length; i++)
            {
                var s = Numeri(stanze[i], 6);
                var stanza = new Bounds();
                stanza.SetMinMax(new Vector3(s[0], s[4] - 0.5f, s[2]), new Vector3(s[1], s[5], s[3]));
                SalentoAtmosphere.Interni.Add((transform, stanza));
                if (i == 0) m_centro = transform.TransformPoint(stanza.center);
            }
            m_vuoto = string.IsNullOrEmpty(d.vuoto) ? null : d.vuoto.Split(',');

            if (!string.IsNullOrEmpty(d.luci))
                foreach (string voce in d.luci.Split(';'))
                {
                    var n = Numeri(voce, 3);
                    var go = new GameObject("lampada");
                    go.transform.SetParent(transform, false);
                    go.transform.localPosition = new Vector3(n[0], n[1], n[2]);
                    var l = go.AddComponent<Light>();
                    l.type = LightType.Point;
                    l.range = d.raggio;
                    l.intensity = 0f;
                    l.color = new Color(1f, 0.86f, 0.64f);
                    l.shadows = LightShadows.None;
                    l.renderMode = LightRenderMode.ForcePixel;         // la stanza è una mesh sola: a vertici farebbe macchie sui muri grandi
                    l.enabled = false;
                    m_luci.Add(l);
                }
            m_lontano = new float[m_luci.Count];

            if (!string.IsNullOrEmpty(d.persone))
                foreach (string voce in d.persone.Split(';'))
                {
                    int i = voce.IndexOf(':');
                    if (i <= 0) continue;
                    string[] chi = voce.Substring(0, i).Split('/');
                    if (!int.TryParse(chi[0], NumberStyles.Integer, Inv, out int modello)) continue;
                    int riserva = 0;
                    if (chi.Length > 1) int.TryParse(chi[1], NumberStyles.Integer, Inv, out riserva);
                    var n = Numeri(voce.Substring(i + 1), 3);
                    m_posti.Add(new Posto { modello = modello, riserva = riserva, dove = new Vector3(n[0], Pavimento(d, n[0], n[1]) + 0.02f, n[1]), giro = n[2], seduto = voce.EndsWith(",seduto") });
                }
            m_prossimo = Time.time + Random.value * 0.4f;
        }

        void Update()
        {
            var io = Ped.Instance;
            if (io == null) return;
            foreach (var p in m_posti)
                if (p.ped != null && p.seduto && p.corpo != null && Paura(p)) Alzati(p, io);
            Sfuma();

            if (Time.time < m_prossimo) return;
            m_prossimo = Time.time + 0.4f;
            float d = Vector3.Distance(io.transform.position, m_centro);
            m_soglia = d < Accese ? Vicine(io.transform.position) : -1f;
            bool vuoto = Vuoto();
            foreach (var p in m_posti)
            {
                if (p.ped == null) { if (d < Arriva && !vuoto) FaiEntrare(p); }
                else if (d > VaVia || vuoto || (!p.ped.IsDead && Sosia(p.ped.Model, p.ped))) Togli(p);
            }
        }

        /// <summary>Misura quanto dista ogni lampada e dice fin dove arrivano le prime quattro. I piani contano il triplo: di sopra la luce di sotto non serve.</summary>
        float Vicine(Vector3 io)
        {
            float soglia = float.MaxValue;
            for (int i = 0; i < m_luci.Count; i++)
            {
                Vector3 v = m_luci[i].transform.position - io;
                v.y = (v.y - 2f) * 3f;                                  // la lampada sta un paio di metri sopra i piedi di chi è in quella stanza
                m_lontano[i] = v.magnitude;
            }
            if (m_luci.Count <= Insieme) return soglia;
            float prima = -1f;
            for (int n = 0; n < Insieme; n++)
            {
                soglia = float.MaxValue;
                foreach (float x in m_lontano) if (x > prima && x < soglia) soglia = x;
                prima = soglia;
            }
            return soglia;
        }

        /// <summary>Le lampade si accendono e si spengono in mezzo secondo: cambiando stanza non si vede lo scatto.</summary>
        void Sfuma()
        {
            for (int i = 0; i < m_luci.Count; i++)
            {
                var l = m_luci[i];
                float meta = m_soglia >= 0f && m_lontano[i] <= m_soglia ? Forza : 0f;
                if (l.intensity == meta) continue;
                l.intensity = Mathf.MoveTowards(l.intensity, meta, Time.deltaTime * 2f * Forza);
                l.enabled = l.intensity > 0f;
            }
        }

        /// <summary>Durante le missioni dell'elenco "vuoto" (quelle in cui lì dentro si spara) non c'è nessuno.</summary>
        bool Vuoto()
        {
            if (m_vuoto == null) return false;
            var m = Missions.MissionManager.Instance;
            string ora = m != null ? m.ActiveMission?.id : null;
            return ora != null && System.Array.IndexOf(m_vuoto, ora) >= 0;
        }

        /// <summary>C'è già in giro, lì attorno, un'altra persona con questa faccia (o è il giocatore stesso)?</summary>
        bool Sosia(int modello, Ped tranne)
        {
            if (Looks.PlayerModel == modello) return true;
            for (int i = 0; i < Ped.All.Count; i++)
            {
                var p = Ped.All[i];
                if (p != null && p != tranne && p.Model == modello && !p.IsDead && (p.transform.position - m_centro).sqrMagnitude < Fuori * Fuori) return true;
            }
            return false;
        }

        void FaiEntrare(Posto p)
        {
            int modello = p.modello;
            if (Sosia(modello, null))
            {
                // il barista è fuori per una missione: il banco resta vuoto. Se invece è il giocatore, ci sta qualcun altro
                if (p.riserva <= 0 || Looks.PlayerModel != modello || Sosia(p.riserva, null)) return;
                modello = p.riserva;
            }
            p.ped = Ped.Spawn(modello, transform.TransformPoint(p.dove), transform.rotation * Quaternion.Euler(0f, p.giro, 0f), modello);
            p.vita = p.ped.Health;
            if (!p.seduto) return;
            Siedi(p, true);
            p.corpo = p.ped.gameObject.AddComponent<CapsuleCollider>();
            p.corpo.radius = 0.25f;
            p.corpo.height = 0.95f;
            p.corpo.center = new Vector3(0f, 0.85f, -0.25f);
            p.ped.Petto = 0.95f;
            p.passante = p.ped.gameObject.AddComponent<SalentoWalker>();
            p.passante.Init(p.ped, modello * 31);
            p.passante.enabled = false;
        }

        /// <summary>La posa è quella di chi sta in sella (Sitting_Idle_Loop): seduta a 45 cm, bacino 33 cm dietro ai piedi.</summary>
        static void Siedi(Posto p, bool giu)
        {
            var cc = p.ped.GetComponent<CharacterController>();
            if (cc != null) cc.enabled = !giu && !p.ped.IsDead;
            var a = p.ped.Animatore;
            if (a == null) return;
            a.SetBool("OnMoto", giu);
            a.SetBool("InCar", giu);
        }

        static bool Paura(Posto p) => p.ped.IsDead || p.passante.InFuga || p.ped.Health < p.vita - 0.5f;

        /// <summary>Spari o botte: si alza e scappa come un passante qualsiasi.</summary>
        static void Alzati(Posto p, Ped io)
        {
            Destroy(p.corpo);
            p.corpo = null;
            Siedi(p, false);
            if (p.ped.IsDead) return;
            p.passante.enabled = true;
            p.passante.PanicFrom(io.transform.position, 6f);
        }

        static void Togli(Posto p)
        {
            if (p.ped != null) Destroy(p.ped.gameObject);
            p.ped = null;
            p.passante = null;
            p.corpo = null;
        }

        void OnDestroy()
        {
            foreach (var p in m_posti) Togli(p);
            SalentoAtmosphere.Interni.RemoveAll(x => x.t == transform);
        }
    }
}
