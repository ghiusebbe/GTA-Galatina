using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le misure della Gym. Ogni prova di gym.json va da un punto "da" a un punto "a"; qui si guarda il giocatore (o la sua auto) e si dice
    /// com'è andata: una riga in alto e, nelle stanze Corpo, Vicoli e Porto, la lampada. Verde vuol dire "come ci si aspetta" (anche quando non si deve passare).
    /// </summary>
    public partial class GymStanze
    {
        class Misurata
        {
            public Gym.Prova p;
            public Renderer luce;
            public Vector3 da, a, verso;
            public float lungo;
            // il tentativo in corso
            public bool dentro, saltato;
            public float t0, v0, fermoDa, vita, conto, ultimo;
            public Vector3 fermoIn;
        }

        readonly List<Misurata> m_corpo = new List<Misurata>(), m_guida = new List<Misurata>(), m_vicoli = new List<Misurata>(), m_porto = new List<Misurata>();
        CharacterController m_cc;
        Ped m_ccDi;
        Car m_auto;
        float m_kmhPrima, m_urtoVisto, m_ariaDa = -1f, m_ariaKmh;
        Vector3 m_ariaP;
        int m_coniGiu;

        void PreparaProve(Gym.Dati gym)
        {
            foreach (var p in gym.prove)
            {
                var m = new Misurata { p = p, da = Gym.V(p.da), a = Gym.V(p.a) };
                Vector3 d = m.a - m.da;
                d.y = 0f;
                m.lungo = d.magnitude;
                m.verso = m.lungo > 0.01f ? d / m.lungo : Vector3.forward;
                if (Gym.Oggetti.TryGetValue("luce_" + p.id, out var luce)) m.luce = luce.GetComponent<Renderer>();
                if (p.s == "corpo") m_corpo.Add(m);
                else if (p.s == "guida") m_guida.Add(m);
                else if (p.s == "porto") m_porto.Add(m);
                else if (p.s == "vicoli") { m.lungo = Mathf.Abs(m.a.x - m.da.x) + Mathf.Abs(m.a.z - m.da.z); m_vicoli.Add(m); }
            }
            foreach (var e in gym.pezzi) if (e.s == "vicoli" && e.f != "rampa" && e.d[1] > 0.3f && !Gym.OggettoASe(e)) m_muri.Add(e);
        }

        /// <summary>Butta i tentativi a metà (ci si è spostati dal pannello).</summary>
        void Disarma()
        {
            foreach (var m in m_corpo) m.dentro = false;
            foreach (var m in m_guida) m.dentro = false;
            foreach (var m in m_porto) m.dentro = false;
            foreach (var m in m_vicoli) { m.dentro = false; m.ultimo = float.NaN; }
            m_ariaDa = -1f;
        }

        void SpegniLampade(string stanza)
        {
            foreach (var m in m_corpo) if (m.p.s == stanza) Accendi(m, "spenta");
            foreach (var m in m_vicoli) if (m.p.s == stanza) Accendi(m, "spenta");
            foreach (var m in m_porto) if (m.p.s == stanza) Accendi(m, "spenta");
            Disarma();
        }

        static void Accendi(Misurata m, string colore)
        {
            if (m.luce != null) m.luce.sharedMaterial = Gym.Materiale(SalentoWorld.Instance.Materials, colore);
        }

        void Esito(Misurata m, bool riuscita, string testo)
        {
            m.dentro = false;
            bool giusto = riuscita == m.p.atteso;
            Accendi(m, giusto ? "verde" : "accesa_no");
            Di(testo + (giusto ? "" : m.p.atteso ? " (dovevi riuscirci)" : " (non dovevi riuscirci)"), giusto ? Hud.Verde : Hud.Rosso, 5f);
        }

        /// <summary>"40 cm", "1,3 m", "55 gradi".</summary>
        static string Quanto(Gym.Prova p) => (p.valore == Mathf.Round(p.valore) ? p.valore.ToString("0") : Uno(p.valore)) + " " + p.unita;

        void Misura(Ped ped)
        {
            if (m_qui.id == "porto") { MisuraPorto(ped); return; }
            if (m_qui.id == "vicoli") MisuraVisuale(ped);
            if (!ped.IsInCraft) { m_auto = null; if (m_qui.id == "corpo") MisuraCorpo(ped); }
            else if (ped.CurrentVehicle != null && ped.CurrentVehicle.Driver == ped) MisuraGuida(ped.CurrentVehicle);
        }

        // ------------------------------------------------------------------ a piedi

        void MisuraCorpo(Ped ped)
        {
            if (m_ccDi != ped) { m_ccDi = ped; m_cc = ped.GetComponent<CharacterController>(); }
            Vector3 io = ped.transform.position;
            bool aTerra = m_cc != null && m_cc.enabled && m_cc.isGrounded, salta = SiPuo && Comandi.Giu(KeyCode.Space);
            foreach (var m in m_corpo)
            {
                Vector3 r = io - m.da;
                float avanti = r.x * m.verso.x + r.z * m.verso.z, lato = Mathf.Abs(r.x * m.verso.z - r.z * m.verso.x);
                bool caduta = m.p.tipo == "caduta";        // da 26 metri, correndo, si atterra 13 metri più in là
                if (lato > (caduta ? 7f : 2.8f) || avanti < (caduta ? -12f : -3f) || avanti > m.lungo + (caduta ? 16f : 3f)) { m.dentro = false; continue; }
                switch (m.p.tipo)
                {
                    case "scavalca": Scavalca(m, io, avanti, aTerra, salta); break;
                    case "caduta": Caduta(m, ped, io, aTerra); break;
                    case "salta": Salta(m, io, avanti, aTerra); break;
                    default: Cammina(m, ped, avanti, io.y, aTerra, salta); break;      // gradini, salite, cunicoli
                }
            }
        }

        /// <summary>Si prova saltando a meno di un metro dal muretto: un secondo e mezzo dopo o si è sopra o no.</summary>
        void Scavalca(Misurata m, Vector3 io, float avanti, bool aTerra, bool salta)
        {
            if (salta && io.y < m.da.y + 0.2f && avanti > m.lungo - 1.3f && avanti < m.lungo) { m.dentro = true; m.t0 = Time.time; }
            if (!m.dentro) return;
            if (avanti > m.lungo + 0.4f || (aTerra && Mathf.Abs(io.y - m.a.y) < 0.12f)) Esito(m, true, "Muretto da " + Quanto(m.p) + ": scavalcato");
            else if (Time.time - m.t0 > 1.5f) Esito(m, false, "Muretto da " + Quanto(m.p) + ": non si scavalca");
        }

        void Caduta(Misurata m, Ped ped, Vector3 io, bool aTerra)
        {
            if (aTerra && io.y > m.da.y - 0.3f) { m.dentro = true; m.t0 = Time.time; m.vita = ped.Health; m.conto = -1f; return; }
            if (!m.dentro) return;
            if (ped.IsDead) { Esito(m, false, "Caduta da " + Quanto(m.p) + ": mortale"); return; }
            if (io.y > m.a.y + 0.4f || !aTerra) return;
            // a terra: il danno arriva nello stesso fotogramma o in quello dopo
            if (m.conto < 0f) { m.conto = Time.time; return; }
            if (Time.time - m.conto < 0.2f) return;
            int persa = Mathf.RoundToInt(m.vita - ped.Health);
            Esito(m, true, "Caduta da " + Quanto(m.p) + (persa > 0 ? ": vita -" + persa : ": nessun danno"));
        }

        /// <summary>Da una pedana all'altra. Il punto "a" sta un metro dopo l'orlo.</summary>
        void Salta(Misurata m, Vector3 io, float avanti, bool aTerra)
        {
            if (aTerra && avanti < m.lungo * 0.5f && Mathf.Abs(io.y - m.da.y) < 0.2f) { m.dentro = true; return; }
            if (!m.dentro) return;
            if (io.y < m.da.y - 0.9f) Esito(m, false, "Fosso da " + Quanto(m.p) + ": troppo largo");
            else if (aTerra && avanti > m.lungo - 1.2f && io.y > m.a.y - 0.2f) Esito(m, true, "Fosso da " + Quanto(m.p) + ": saltato");
        }

        /// <summary>Gradini, salite e cunicoli: si passa camminando. Chi spinge e resta fermo per un secondo e mezzo non passa; chi salta non vale.</summary>
        void Cammina(Misurata m, Ped ped, float avanti, float y, bool aTerra, bool salta)
        {
            if (avanti < 0.8f) { m.dentro = avanti > -1.5f && y < m.da.y + 0.2f; m.saltato = false; m.fermoDa = Time.time; m.fermoIn = ped.transform.position; return; }
            if (!m.dentro) return;
            if (salta) m.saltato = true;
            if (m.saltato) return;
            bool cunicolo = m.p.tipo == "cunicolo";
            string che = cunicolo ? "Cunicolo alto " : m.p.unita == "cm" ? "Gradino da " : "Salita di ";
            if (aTerra && avanti > m.lungo - 0.6f && y > m.a.y - 0.15f) { Esito(m, true, che + Quanto(m.p) + ": si passa"); return; }

            float spinge = ped.Movement.x * m.verso.x + ped.Movement.z * m.verso.z;
            Vector3 mosso = ped.transform.position - m.fermoIn;
            if (spinge < 0.5f || mosso.x * mosso.x + mosso.z * mosso.z > 0.04f) { m.fermoDa = Time.time; m.fermoIn = ped.transform.position; return; }
            if (Time.time - m.fermoDa < 1.5f) return;
            m.fermoDa = Time.time;
            if (cunicolo && m.p.valore < 1.75f && !ped.IsCrouching) Di(Tocco.Mostra ? "Qui si passa accovacciati" : "Qui si passa accovacciati (" + Comandi.Nome(KeyCode.C) + ")", Hud.Tufo, 3f);
            else Esito(m, false, che + Quanto(m.p) + ": non si passa");
        }

        // ------------------------------------------------------------------ la visuale nei vicoli

        readonly List<Gym.Pezzo> m_muri = new List<Gym.Pezzo>();
        Camera m_cam;

        /// <summary>
        /// Da un capo all'altro del passaggio, in un verso o nell'altro, a ogni fotogramma si guarda se la visuale sta dentro un muro: il suo centro o uno
        /// degli angoli del piano vicino, quello da cui comincia l'immagine (se uno entra nel muro, lì si vede attraverso).
        /// </summary>
        void MisuraVisuale(Ped ped)
        {
            if (m_cam == null) m_cam = Camera.main;
            if (m_cam == null) return;
            Vector3 io = ped.IsInVehicle ? ped.CurrentVehicle.transform.position : ped.transform.position;
            foreach (var m in m_vicoli)
            {
                float s = Lungo(m, io, out float lato);
                if (lato > 2.2f) { m.dentro = false; m.ultimo = float.NaN; continue; }
                float prima = m.ultimo;
                m.ultimo = s;
                if (!m.dentro)
                {
                    bool avanti = prima < 0f && s >= 0f, indietro = prima > m.lungo && s <= m.lungo;      // con NaN sono falsi tutti e due
                    if (!avanti && !indietro) continue;
                    m.dentro = true;
                    m.conto = 0f;                       // secondi con la visuale in un muro
                    m.vita = float.MaxValue;            // quanto si è avvicinata
                    m.v0 = avanti ? 1f : -1f;
                    m.t0 = Time.time;
                }
                if (NeiMuri()) m.conto += Time.deltaTime;
                m.vita = Mathf.Min(m.vita, Vector3.Distance(m_cam.transform.position, io + Vector3.up * 1.4f));
                if (m.v0 > 0f ? s < 0f : s > m.lungo) { m.dentro = false; continue; }      // tornato indietro: non vale
                if (m.v0 > 0f ? s < m.lungo : s > 0f) continue;
                string dove = m.p.id == "gomito" ? "Gomito" : m.p.id == "arco" ? "Arco basso" : m.p.id == "portico" ? "Portico" : "Vicolo da " + Quanto(m.p);
                dove += ped.IsInVehicle ? ", in " + VehicleCatalog.GetName(ped.CurrentVehicle.Model) : ", a piedi";
                if (m.conto > 0f) Esito(m, false, $"{dove}: la visuale è stata dentro un muro per {Uno(Mathf.Max(0.1f, m.conto))} secondi");
                else Esito(m, true, $"{dove}: la visuale non è mai entrata nei muri (la più vicina: {Uno(m.vita)} metri)");
            }
        }

        /// <summary>A che metro del passaggio si è (meno di zero = prima dell'imbocco) e quanto di lato. Il gomito gira nel punto (x di "a", z di "da").</summary>
        static float Lungo(Misurata m, Vector3 io, out float lato)
        {
            float primo = Mathf.Abs(m.a.x - m.da.x), secondo = Mathf.Abs(m.a.z - m.da.z);
            float su = (io.x - m.da.x) * Mathf.Sign(m.a.x - m.da.x);
            lato = Mathf.Abs(io.z - m.da.z);
            if (secondo < 0.1f) return su;
            float dopo = (io.z - m.da.z) * Mathf.Sign(m.a.z - m.da.z), latoDopo = Mathf.Abs(io.x - m.a.x);
            if (latoDopo >= lato && su < primo + 2.2f) return su;       // nel primo tratto
            lato = latoDopo;
            return primo + Mathf.Max(0f, dopo);
        }

        bool NeiMuri()
        {
            if (NelMuro(m_cam.transform.position)) return true;
            for (int i = 0; i < 4; i++)
                if (NelMuro(m_cam.ViewportToWorldPoint(new Vector3(i & 1, i >> 1, m_cam.nearClipPlane)))) return true;
            return false;
        }

        /// <summary>Dentro un pezzo della stanza dei vicoli, di almeno un centimetro (lì le scatole sono tutte dritte).</summary>
        bool NelMuro(Vector3 p)
        {
            foreach (var e in m_muri)
            {
                float x = Mathf.Abs(p.x - e.p[0]), y = p.y - e.p[1], z = Mathf.Abs(p.z - e.p[2]);
                if (y < 0.01f || y > e.d[1] - 0.01f) continue;
                if (e.f == "cilindro" ? x * x + z * z < (e.d[0] - 0.01f) * (e.d[0] - 0.01f) : x < e.d[0] * 0.5f - 0.01f && z < e.d[2] * 0.5f - 0.01f) return true;
            }
            return false;
        }

        // ------------------------------------------------------------------ in auto

        void MisuraGuida(Car car)
        {
            float kmh = Mathf.Abs(car.Speed) * 3.6f;
            if (m_auto != car) { m_auto = car; m_kmhPrima = kmh; m_urtoVisto = car.LastCrash; m_ariaDa = -1f; Disarma(); }
            Vector3 io = car.transform.position;
            bool urto = car.LastCrash > m_urtoVisto;
            m_urtoVisto = car.LastCrash;
            foreach (var m in m_guida)
            {
                if (m.p.tipo == "curva") { Curva(m, io); continue; }
                Vector3 r = io - m.da;
                float avanti = r.x * m.verso.x + r.z * m.verso.z, lato = Mathf.Abs(r.x * m.verso.z - r.z * m.verso.x);
                bool strada = m.p.tipo == "spunto" || m.p.tipo == "frenata" || m.p.tipo == "urto";
                if (lato > (strada ? 9f : m.p.tipo == "slalom" ? 7f : 4.5f) || avanti < -12f) { m.dentro = false; m.ultimo = 0f; continue; }
                switch (m.p.tipo)
                {
                    case "slalom": Slalom(m, avanti); break;
                    case "salto_auto": SaltoAuto(m, car, io, avanti, kmh); break;
                    case "fondo": Fondo(m, avanti, kmh); break;
                    case "spunto": Spunto(m, car, kmh); break;
                    case "frenata": Frenata(m, avanti, kmh); break;
                    case "urto": if (urto && avanti > m.lungo - 12f) Muro(m); else if (m.dentro) Muro(m, avanti); break;
                }
            }
            m_kmhPrima = kmh;
        }

        /// <summary>Vero nel fotogramma in cui si passa la linea di partenza.</summary>
        static bool Parte(Misurata m, float avanti)
        {
            bool via = !m.dentro && m.ultimo < 0f && avanti >= 0f && avanti < 6f;
            m.ultimo = avanti;
            if (via) { m.dentro = true; m.t0 = Time.time; }
            return via;
        }

        void Slalom(Misurata m, float avanti)
        {
            if (Parte(m, avanti)) m_coniGiu = 0;
            if (!m.dentro || avanti < m.lungo) return;
            m.dentro = false;
            Di($"Slalom: {Uno(Time.time - m.t0)} secondi, {(m_coniGiu == 0 ? "nessun cono toccato" : m_coniGiu == 1 ? "un cono toccato" : m_coniGiu + " coni toccati")}",
                m_coniGiu == 0 ? Hud.Verde : Hud.Tufo, 6f);
        }

        void SaltoAuto(Misurata m, Car car, Vector3 io, float avanti, float kmh)
        {
            if (Parte(m, avanti)) m_ariaDa = -1f;
            if (!m.dentro) return;
            if (avanti > m.lungo + 40f) { m.dentro = false; return; }
            if (car.RuoteATerra == 0)
            {
                if (m_ariaDa < 0f) { m_ariaDa = Time.time; m_ariaP = io; m_ariaKmh = kmh; }
                return;
            }
            if (m_ariaDa < 0f) return;
            float volo = Time.time - m_ariaDa;
            m_ariaDa = -1f;
            if (volo < 0.25f) return;       // un sobbalzo, non un salto
            float metri = new Vector2(io.x - m_ariaP.x, io.z - m_ariaP.z).magnitude;
            m.dentro = false;
            Di($"Salto dalla rampa di {Quanto(m.p)}: {Uno(metri)} metri a {Orari(m_ariaKmh)}, in aria {Uno(volo)} secondi", Hud.Verde, 6f);
        }

        void Fondo(Misurata m, float avanti, float kmh)
        {
            if (Parte(m, avanti)) m.v0 = kmh;
            if (!m.dentro || avanti < m.lungo) return;
            m.dentro = false;
            string nome = m.p.id == "fondo_terra" ? "Terra battuta" : m.p.id == "fondo_sabbia" ? "Sabbia" : "Asfalto";
            Di($"{nome}: {m.lungo:0} metri in {Uno(Time.time - m.t0)} secondi, da {m.v0:0} a {Orari(kmh)}", Hud.Verde, 6f);
        }

        /// <summary>Da ferma a 100: il tempo parte quando l'auto si muove.</summary>
        void Spunto(Misurata m, Car car, float kmh)
        {
            if (kmh < 1f) { m.dentro = true; m.t0 = Time.time; return; }
            if (!m.dentro) return;
            if (kmh >= m.p.valore) { m.dentro = false; Di($"Da 0 a {m.p.valore:0}: {Uno(Time.time - m.t0)} secondi", Hud.Verde, 6f); }
            else if (car.accelerator <= 0f && Time.time - m.t0 > 1f) m.dentro = false;     // ha lasciato il gas: non vale più
        }

        /// <summary>Dalla riga in poi si frena: conta quanto si è lontani dalla riga quando l'auto è ferma.</summary>
        void Frenata(Misurata m, float avanti, float kmh)
        {
            if (Parte(m, avanti)) m.v0 = kmh;
            if (!m.dentro) return;
            if (avanti > 150f || Time.time - m.t0 > 20f || kmh > m.v0 + 5f) { m.dentro = false; return; }     // tira dritto verso il muro
            if (kmh > 0.8f) return;
            m.dentro = false;
            Di($"Frenata da {Orari(m.v0)}: ferma in {Uno(avanti)} metri" + (Mathf.Abs(m.v0 - 50f) < 4f ? $" (attesi {m.p.valore:0})" : ""), Hud.Verde, 7f);
        }

        void Muro(Misurata m)
        {
            if (m.dentro) return;
            m.dentro = true;
            m.t0 = Time.time;
            m.v0 = m_kmhPrima;
        }

        /// <summary>Un secondo dopo l'urto si guarda da che parte del muro è finita l'auto.</summary>
        void Muro(Misurata m, float avanti)
        {
            if (Time.time - m.t0 < 1f) return;
            Esito(m, avanti < m.lungo, $"Muro preso a {Orari(m.v0)}: " + (avanti < m.lungo ? "ha tenuto" : "l'auto ci è passata attraverso"));
        }

        /// <summary>Un giro completo attorno al centro della curva, in un verso o nell'altro.</summary>
        void Curva(Misurata m, Vector3 io)
        {
            float x = io.x - (m.a.x - m.p.valore), z = io.z - m.a.z, raggio = Mathf.Sqrt(x * x + z * z), angolo = Mathf.Atan2(x, z) * Mathf.Rad2Deg;
            if (raggio < m.p.valore - 4f || raggio > m.p.valore + 6f) { m.dentro = false; return; }
            if (!m.dentro) { m.dentro = true; m.t0 = Time.time; m.conto = 0f; m.lungo = 0f; m.ultimo = angolo; return; }
            float passo = Mathf.DeltaAngle(m.ultimo, angolo);
            m.ultimo = angolo;
            m.conto += passo;
            m.lungo += Mathf.Abs(passo) * Mathf.Deg2Rad * raggio;
            if (Mathf.Abs(m.conto) < 360f) return;
            float t = Time.time - m.t0;
            Di($"Giro della curva da {Quanto(m.p)}: {Uno(t)} secondi, in media {Orari(m.lungo / t * 3.6f)}", Hud.Verde, 5f);
            m.dentro = false;
        }

        static string Orari(float v) => v.ToString("0") + " km/h";

        // ------------------------------------------------------------------ sagome e coni

        void GuardaBirilli(Ped ped)
        {
            foreach (var b in m_birilli)
            {
                if (b.giu || b.rb.IsSleeping()) continue;
                if ((b.t.position - b.p).sqrMagnitude < 0.02f && b.t.up.y > 0.95f) continue;
                b.giu = true;
                if (b.id.StartsWith("cono_")) { m_coniGiu++; continue; }
                float d = Vector3.Distance(new Vector3(b.p.x, 0f, b.p.z), new Vector3(ped.transform.position.x, 0f, ped.transform.position.z));
                Di($"Sagoma giù: {Uno(d)} metri, {Weapons.Get(ped.Weapon).name}", Hud.Verde, 4f);
            }
        }
    }
}
