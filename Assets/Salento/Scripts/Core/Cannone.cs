using System.Collections.Generic;
using Salento.World;
using UnityEngine;

namespace Salento.Core
{
    /// <summary>
    /// Il cannone del jet: due gondole sotto le ali che sparano a turno dritto davanti al muso. I colpi viaggiano davvero
    /// (circa 900 m/s) e scoppiano dove arrivano. Danni, cadenza e gittata sono in <see cref="Weapons"/>, alla voce Cannone.
    /// La mira è aiutata, di poco, sui nemici (militari, pattuglie), mai sui passanti.
    /// </summary>
    public class Cannone : MonoBehaviour
    {
        /// <summary>Punta della canna destra; la sinistra è allo specchio. Le stesse misure sono in gondole() di Tools/modelli/aeroporto.py.</summary>
        static readonly Vector3 Bocca = new Vector3(2.35f, 1.02f, 2.25f);
        const float Muso = 6.3f;                      // davanti a questo punto non c'è più niente dell'aereo
        const float Linea = 1.3f;                     // altezza della linea di mira: da terra prende la pancia di un jet, un'auto, una persona
        const float VColpo = 900f;                    // m/s
        const float Vicino = 40f;                     // le due canne non si incrociano più vicino di così

        /// <summary>Grilletto: chi pilota lo tiene premuto a ogni fotogramma (si azzera da solo).</summary>
        [System.NonSerialized] public bool fuoco;
        /// <summary>Dove arrivano i colpi sparati adesso: lì l'HUD disegna il mirino.</summary>
        public Vector3 Mira { get; private set; }
        /// <summary>La mira aiutata ha preso un nemico.</summary>
        public bool Agganciato { get; private set; }

        struct Colpo { public Vector3 p, dir; public float v, resta; public Ped chi; }
        readonly List<Colpo> m_colpi = new List<Colpo>();
        Aereo m_jet;
        float m_prossimo;
        int m_lato = 1;

        void Awake() => m_jet = GetComponent<Aereo>();

        void Update()
        {
            bool spara = fuoco;
            fuoco = false;
            var pilota = m_jet.Driver;
            if (pilota != null && !pilota.IsDead && !m_jet.IsWrecked)
            {
                var w = Weapons.Get(Weapons.Cannone);
                Punta(w, pilota);
                // la cadenza non dipende dai fotogrammi: il resto del tempo passa al colpo dopo
                if (m_prossimo < Time.time - Time.deltaTime) m_prossimo = Time.time;
                for (; spara && m_prossimo <= Time.time; m_prossimo += w.interval) Spara(w, pilota);
            }
            for (int i = m_colpi.Count - 1; i >= 0; i--) if (!Avanza(i, Time.deltaTime)) m_colpi.RemoveAt(i);
        }

        void Punta(in Weapons.Weapon w, Ped pilota)
        {
            Vector3 f = transform.forward, o = transform.TransformPoint(0f, Linea, Muso);
            Mira = Physics.Raycast(o, f, out var h, w.range, ~0, QueryTriggerInteraction.Ignore) ? h.point : o + f * w.range;
            Agganciato = false;
            float cono = Comandi.PadRecente || Tocco.Attivo ? 4f : 2.5f;      // con la leva sullo schermo si mira come col pad, non come col mouse
            var tutti = PedAI.All;
            for (int i = 0; i < tutti.Count; i++)
            {
                var ai = tutti[i];
                var p = ai.MyPed;
                if (ai.mode == PedAI.Mode.Hostile && p != null && p != pilota && !p.IsDead && !p.IsInVehicle)
                    Prova(p.transform, 1f, Vector3.zero, o, f, w.range, ref cono);
            }
            for (int i = 0; i < Car.All.Count; i++)
            {
                var c = Car.All[i];
                if (c != null && !c.IsWrecked && c.Model == WantedSystem.PatrolCarModel && c.Driver != null && c.Driver != Ped.Instance)
                    Prova(c.transform, 0.7f, c.RigidBody != null ? c.RigidBody.linearVelocity : Vector3.zero, o, f, w.range, ref cono);
            }
        }

        /// <summary>Se il nemico è più vicino al mirino di quello di prima, e in vista, si mira lì (in anticipo, se corre).</summary>
        void Prova(Transform chi, float alto, Vector3 corre, Vector3 o, Vector3 f, float gittata, ref float cono)
        {
            Vector3 p = chi.position + Vector3.up * alto;
            float d = Vector3.Distance(p, o);
            if (d < Vicino || d > gittata) return;
            p += corre * (d / VColpo);
            float ang = Vector3.Angle(f, p - o);
            if (ang >= cono) return;
            if (Physics.Raycast(o, (p - o) / d, out var h, d - 1.5f, ~0, QueryTriggerInteraction.Ignore) && h.collider.transform.root != chi.root) return;
            cono = ang;
            Mira = p;
            Agganciato = true;
        }

        void Spara(in Weapons.Weapon w, Ped pilota)
        {
            m_lato = -m_lato;
            Vector3 o = transform.TransformPoint(m_lato * Bocca.x, Bocca.y, Bocca.z), f = transform.forward;
            Vector3 centro = transform.TransformPoint(0f, Linea, Bocca.z);
            float lontano = Vector3.Distance(Mira, centro);
            Vector3 punto = lontano > Vicino ? Mira : centro + (Mira - centro) * (Vicino / Mathf.Max(lontano, 1f));
            Vector3 dir = ((punto - o).normalized + Random.insideUnitSphere * w.spread).normalized;
            float v = VColpo + Mathf.Max(0f, m_jet.Speed);
            m_colpi.Add(new Colpo { p = o, dir = dir, v = v, resta = w.range, chi = pilota });

            // la scia dura quanto il volo del colpo: si spegne dove scoppia
            float volo = Physics.Raycast(o, dir, out var h, w.range, ~0, QueryTriggerInteraction.Ignore) ? h.distance : w.range;
            Effetti.Tracciante(o, dir * v, volo / v);
            Effetti.Lampo(o, f, 2.6f, m_jet.Velocita);
            SalentoAudio.PlayShot(Weapons.Cannone, o);
            if (pilota == Ped.Instance) FollowCamera.Colpo(w.recoil, w.shake);
        }

        /// <summary>Un colpo avanti di un passo: false quando è finito.</summary>
        bool Avanza(int i, float dt)
        {
            var c = m_colpi[i];
            float passo = Mathf.Min(c.v * dt, c.resta);
            bool tocca = Physics.Raycast(c.p, c.dir, out var h, passo, ~0, QueryTriggerInteraction.Ignore);
            Vector3 fine = tocca ? h.point : c.p + c.dir * passo;
            var world = SalentoWorld.Instance;
            // in mare: scoppia sul pelo dell'acqua, non sul fondale (a riva è bassa); chi nuota si prende in pieno
            float pelo = Laghi.Pelo(fine, out float lago) ? lago : Boat.WaterY;
            if (fine.y < pelo - 0.05f && world != null && world.SullAcqua(fine, out _) && !(tocca && h.collider.GetComponentInParent<Ped>() != null))
            {
                Effetti.Spruzzo(fine + c.dir * ((pelo - fine.y) / Mathf.Min(c.dir.y, -0.01f)));
                return false;
            }
            if (tocca)
            {
                Scoppia(h, c);
                return false;
            }
            c.p = fine;
            c.resta -= passo;
            m_colpi[i] = c;
            return c.resta > 0f;
        }

        void Scoppia(in RaycastHit h, in Colpo c)
        {
            var w = Weapons.Get(Weapons.Cannone);
            Effetti.Scoppietto(h.point, h.normal);
            SalentoAudio.PlayScoppietto(h.point);
            SalentoChatter.NotifyGunshot(h.point, c.chi);                                  // chi è lì vicino scappa
            var sbarra = h.collider.GetComponent<Sbarra>();
            if (sbarra != null) sbarra.Spezza(c.dir * 9f);
            var auto = h.collider.GetComponentInParent<Car>();
            if (auto != null) auto.HitAt(h.point, 0f, c.chi, 1.2f);                        // i vetri; il danno lo fa lo scoppio
            bool preso = Car.Onda(h.point + h.normal * 0.2f, w.blast, w.damage, w.damage * w.vehicles, w.damage * 0.4f, 0.8f, c.chi, m_jet, out bool ucciso);
            if (c.chi != Ped.Instance) return;
            if (preso && (ucciso || Time.time - Weapons.LastHitTime > 0.15f)) Weapons.RecordPlayerHit(ucciso);
            if (Aeroporto.Dentro(h.point)) WantedSystem.ReportCrime(ZonaMilitare.Stelle);  // sparare sulla base vale come entrarci
        }
    }
}
