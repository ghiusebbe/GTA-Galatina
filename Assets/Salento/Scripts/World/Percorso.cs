using System.Collections.Generic;
using UnityEngine;

namespace Salento.World
{
    /// <summary>
    /// La strada più veloce dal giocatore all'obiettivo, sulla rete stradale del traffico (sensi unici compresi).
    /// Si cerca una volta sola partendo dall'obiettivo e allargandosi, un po' per fotogramma: alla fine ogni incrocio sa qual è
    /// il prossimo. Poi basta seguire la catena da dove si trova il giocatore: se sbaglia strada, la linea si rifà senza cercare di nuovo.
    /// </summary>
    public class Percorso
    {
        const float ViaStretta = 3.5f;   // sotto, un'auto ci passa male
        const float Contromano = 30f;    // un pezzetto contromano vale solo se evita un giro lunghissimo
        const float Raggio = 150f;       // fin dove si cerca la strada più vicina (fuori dai paesi c'è un nodo ogni 100 m almeno)

        const float Accanto = 2.5f;      // due vie così vicine sotto al giocatore valgono uguale

        /// <summary>Un punto della rete: sull'arco da -> a, alla frazione t.</summary>
        struct Posto { public int da, a; public float t, dist, costo; public Vector2 p; }

        /// <summary>Il risultato di una ricerca: per ogni nodo i secondi (a piedi: i metri) che mancano e il nodo dopo.</summary>
        class Mappa { public float[] manca; public int[] dopo; public Posto meta; public bool piedi, intera; }

        readonly RoadNetwork m_net;
        readonly Vector2[] m_pos;
        readonly bool[] m_collegato;     // fa parte della rete grande, non di un pezzetto di strada isolato
        // archi al contrario, tutti di fila: chi arriva nel nodo i sta fra m_primo[i] e m_primo[i + 1]
        readonly int[] m_primo, m_da;
        readonly float[] m_auto, m_piedi;

        Mappa m_pronta, m_nuova;
        readonly List<(float costo, int nodo)> m_coda = new List<(float, int)>();
        readonly HashSet<int> m_attesi = new HashSet<int>();   // i nodi davanti al giocatore: trovati quelli, la strada c'è
        float m_limite;

        public bool Cercando { get; private set; }
        public bool Pronto => m_pronta != null;
        /// <summary>L'ultima ricerca ha guardato tutta la rete: rifarla uguale non troverebbe altro.</summary>
        public bool Intera => m_pronta != null && m_pronta.intera;

        public Percorso(RoadNetwork net)
        {
            m_net = net;
            int n = net.nodes.Count;
            m_pos = new Vector2[n];
            m_primo = new int[n + 1];
            var gruppo = new int[n];
            for (int i = 0; i < n; i++) { m_pos[i] = Piano(net.nodes[i].pos); gruppo[i] = i; }

            foreach (var nodo in net.nodes)
                foreach (var e in nodo.edges) { m_primo[e.to + 1]++; gruppo[Capo(gruppo, nodo.id)] = Capo(gruppo, e.to); }
            for (int i = 0; i < n; i++) m_primo[i + 1] += m_primo[i];
            var posto = (int[])m_primo.Clone();
            m_da = new int[m_primo[n]]; m_auto = new float[m_da.Length]; m_piedi = new float[m_da.Length];
            foreach (var nodo in net.nodes)
                foreach (var e in nodo.edges)
                {
                    int k = posto[e.to]++;
                    m_da[k] = nodo.id;
                    m_auto[k] = Costo(nodo.id, e, false);
                    m_piedi[k] = Costo(nodo.id, e, true);
                }

            var quanti = new int[n];
            int grande = 0;
            for (int i = 0; i < n; i++) { int c = Capo(gruppo, i); if (++quanti[c] > quanti[grande]) grande = c; }
            m_collegato = new bool[n];
            for (int i = 0; i < n; i++) m_collegato[i] = Capo(gruppo, i) == grande;
        }

        static int Capo(int[] gruppo, int i)
        {
            while (gruppo[i] != i) i = gruppo[i] = gruppo[gruppo[i]];
            return i;
        }

        static Vector2 Piano(Vector3 p) => new Vector2(p.x, p.z);

        /// <summary>In auto i secondi; contromano e nei vicoli stretti solo se non c'è altro. A piedi conta solo la distanza.
        /// Le velocità della rete sono quelle del traffico: chi gioca in paese corre di più, quindi la differenza fra le strade si
        /// dimezza (se no da Castro a Tricase si passava da Otranto, 22 km al posto di 17).</summary>
        float Costo(int da, RoadNetwork.Edge e, bool piedi)
        {
            float m = Vector2.Distance(m_pos[da], m_pos[e.to]);
            return piedi ? m : m / (10f + e.speed * 0.5f) * (e.contromano ? Contromano : 1f) * (e.width < ViaStretta ? 3f : 1f);
        }

        /// <summary>Comincia a cercare la strada per arrivare alla meta. Finché non ha finito vale quella di prima.</summary>
        public void Cerca(Vector3 meta, Vector3 giocatore, bool piedi)
        {
            Cercando = false;
            if (!TrovaMeta(Piano(meta), piedi, out var m)) { m_pronta = null; return; }
            if (m_nuova == null) m_nuova = new Mappa { manca = new float[m_pos.Length], dopo = new int[m_pos.Length] };
            m_nuova.meta = m; m_nuova.piedi = piedi; m_nuova.intera = false;
            for (int i = 0; i < m_nuova.manca.Length; i++) { m_nuova.manca[i] = float.MaxValue; m_nuova.dopo[i] = -1; }
            m_coda.Clear();
            m_limite = float.MaxValue;
            m_attesi.Clear();
            var io = Piano(giocatore);
            foreach (var (da, e) in Attorno(io, StradaVicina(io, null) + Accanto)) m_attesi.Add(e.to);
            Parti(m.da, m.t * m.costo);
            if (m_net.TryGetEdge(m.a, m.da, out var ritorno)) Parti(m.a, (1f - m.t) * Costo(m.a, ritorno, piedi));
            else if (m.t > 0.999f) Parti(m.a, 0f);   // giusto sull'incrocio: vale anche arrivarci dalle altre vie
            Cercando = true;
        }

        void Parti(int nodo, float costo)
        {
            if (costo >= m_nuova.manca[nodo]) return;
            m_nuova.manca[nodo] = costo;
            Metti(costo, nodo);
        }

        /// <summary>Va avanti di qualche nodo. Vero quando ha appena finito.</summary>
        public bool Avanza(int passi)
        {
            if (!Cercando) return false;
            var costi = m_nuova.piedi ? m_piedi : m_auto;
            while (passi-- > 0)
            {
                if (m_coda.Count == 0) { m_nuova.intera = true; return Finito(); }
                var (costo, nodo) = Togli();
                if (costo > m_nuova.manca[nodo]) continue;   // voce vecchia
                if (costo > m_limite) return Finito();
                // arrivati dal giocatore: ancora un po' attorno, per quando cambia strada, e basta
                if (m_attesi.Remove(nodo) && m_attesi.Count == 0) m_limite = costo * 1.3f + (m_nuova.piedi ? 500f : 60f);
                for (int k = m_primo[nodo]; k < m_primo[nodo + 1]; k++)
                {
                    int da = m_da[k];
                    float c = costo + costi[k];
                    if (c >= m_nuova.manca[da]) continue;
                    m_nuova.manca[da] = c; m_nuova.dopo[da] = nodo;
                    Metti(c, da);
                }
            }
            return false;
        }

        bool Finito()
        {
            Cercando = false;
            var vecchia = m_pronta; m_pronta = m_nuova; m_nuova = vecchia;
            return true;
        }

        /// <summary>La linea sulla mappa (x, z) dalla strada dove si trova il giocatore a quella dell'obiettivo. Falso se non c'è.</summary>
        public bool Traccia(Vector3 giocatore, List<Vector2> linea)
        {
            linea.Clear();
            if (m_pronta == null || !TrovaPartenza(Piano(giocatore), out var qui)) return false;
            linea.Add(qui.p);
            if (!Diretto(qui))
                for (int nodo = qui.a, giri = 0; nodo >= 0 && giri < m_pos.Length; nodo = m_pronta.dopo[nodo], giri++) linea.Add(m_pos[nodo]);
            linea.Add(m_pronta.meta.p);
            return true;
        }

        /// <summary>L'obiettivo è più avanti sullo stesso arco: niente incroci in mezzo.</summary>
        bool Diretto(Posto q)
        {
            var m = m_pronta.meta;
            return (q.da == m.da && q.a == m.a && q.t <= m.t) || (q.da == m.a && q.a == m.da && q.t <= 1f - m.t);
        }

        /// <summary>Gli archi della rete grande che passano entro r metri da p.</summary>
        IEnumerable<(int da, RoadNetwork.Edge e)> Attorno(Vector2 p, float r)
        {
            foreach (int id in m_net.Near(new Vector3(p.x, 0f, p.y), Mathf.Max(r, Raggio)))
            {
                if (!m_collegato[id]) continue;
                foreach (var e in m_net.nodes[id].edges)
                    if (Su(id, e, p, false).dist <= r) yield return (id, e);
            }
        }

        /// <summary>Metri fino alla strada più vicina; con una mappa, solo fra quelle da cui si arriva all'obiettivo.</summary>
        float StradaVicina(Vector2 p, Mappa solo)
        {
            float d = float.MaxValue;
            for (float r = Raggio; r < 3000f && d == float.MaxValue; r *= 4f)
                foreach (var (da, e) in Attorno(p, r))
                    if (solo == null || solo.manca[e.to] < float.MaxValue) d = Mathf.Min(d, Su(da, e, p, false).dist);
            return d;
        }

        bool TrovaMeta(Vector2 p, bool piedi, out Posto best)
        {
            best = new Posto { dist = float.MaxValue };
            float vicina = StradaVicina(p, null);
            if (vicina == float.MaxValue) return false;
            foreach (var (da, e) in Attorno(p, vicina + 0.01f))
            {
                var q = Su(da, e, p, piedi);
                if (q.dist < best.dist) best = q;
            }
            return best.dist < float.MaxValue;
        }

        /// <summary>La strada sotto al giocatore. Fra i due versi di marcia (e fra le vie di un incrocio) quella da cui si arriva prima.
        /// Se la ricerca non è arrivata fin lì non si ripiega su un'altra strada, a meno che non ce ne sia proprio modo.</summary>
        bool TrovaPartenza(Vector2 p, out Posto best)
        {
            best = default;
            float bestTot = float.MaxValue;
            for (int giro = 0; giro < (m_pronta.intera ? 2 : 1) && bestTot == float.MaxValue; giro++)
            {
                float vicina = StradaVicina(p, giro == 0 ? null : m_pronta);
                if (vicina == float.MaxValue) return false;
                foreach (var (da, e) in Attorno(p, vicina + Accanto))
                {
                    var q = Su(da, e, p, m_pronta.piedi);
                    if (!Diretto(q) && m_pronta.manca[e.to] == float.MaxValue) continue;
                    float tot = Diretto(q) ? 0f : (1f - q.t) * q.costo + m_pronta.manca[e.to];
                    if (tot < bestTot) { bestTot = tot; best = q; }
                }
            }
            return bestTot < float.MaxValue;
        }

        Posto Su(int da, RoadNetwork.Edge e, Vector2 p, bool piedi)
        {
            Vector2 a = m_pos[da], d = m_pos[e.to] - a;
            float t = Mathf.Clamp01(Vector2.Dot(p - a, d) / Mathf.Max(d.sqrMagnitude, 0.01f));
            Vector2 q = a + d * t;
            return new Posto { da = da, a = e.to, t = t, p = q, dist = Vector2.Distance(p, q), costo = Costo(da, e, piedi) };
        }

        // ------------------------------------------------------------------ coda: in cima sempre il costo più basso

        void Metti(float costo, int nodo)
        {
            int i = m_coda.Count;
            m_coda.Add((costo, nodo));
            while (i > 0 && m_coda[(i - 1) / 2].costo > costo) { m_coda[i] = m_coda[(i - 1) / 2]; i = (i - 1) / 2; }
            m_coda[i] = (costo, nodo);
        }

        (float costo, int nodo) Togli()
        {
            var cima = m_coda[0];
            var x = m_coda[m_coda.Count - 1];
            m_coda.RemoveAt(m_coda.Count - 1);
            int n = m_coda.Count;
            if (n == 0) return cima;
            int i = 0;
            for (int f = 1; f < n; f = 2 * i + 1)
            {
                if (f + 1 < n && m_coda[f + 1].costo < m_coda[f].costo) f++;
                if (m_coda[f].costo >= x.costo) break;
                m_coda[i] = m_coda[f]; i = f;
            }
            m_coda[i] = x;
            return cima;
        }
    }
}
