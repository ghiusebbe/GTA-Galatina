using System.Collections;
using Salento.Core;
using Salento.Geo;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>Che cosa succede dopo una chiamata: la Pandora di Gino, il taxi, don Mimmo che ripara. Le chiamate sono in MissionHUD.Telefono.cs.</summary>
    public partial class SalentoActivities
    {
        static readonly Color s_rossoPandora = new Color(0.55f, 0.07f, 0.06f);
        const int ModelloPandora = 410;
        Car m_pandora;          // Gino ne ha una sola: la prossima volta viene a prendersi quella lasciata in giro

        /// <summary>Gino lascia la Pandora sulla via più vicina, dove il giocatore non sta guardando, e la segna sulla mappa.</summary>
        public void PortaLaPandora() => StartCoroutine(Porta());

        IEnumerator Porta()
        {
            yield return new WaitForSeconds(2.5f);
            Vector3 p = Vector3.zero;
            Quaternion r = Quaternion.identity;
            // finché ogni posto è sotto gli occhi aspetta che si giri; dopo un po' va bene anche uno lontano
            for (float fino = Time.time + 12f; !Posteggio(Time.time > fino, ref p, ref r);)
            {
                if (Ped.Instance == null) yield break;
                if (Time.time > fino)
                {
                    p = SalentoWorld.Instance.FindFreeSpot(Ped.Instance.transform.position - Ped.Instance.transform.forward * 25f, 2.5f);
                    r = TrafficManager.LungoLaVia(p, Quaternion.identity);
                    break;
                }
                yield return new WaitForSeconds(0.5f);
            }
            if (m_pandora != null && m_pandora.Driver == null && !TrafficManager.InVista(m_pandora.transform.position)) Destroy(m_pandora.gameObject);
            m_pandora = Car.Create(ModelloPandora, p, r);
            m_pandora.Paint(s_rossoPandora);
            m_pandora.nonRubata = true;
            if (SalentoMinimap.Instance != null) SalentoMinimap.Instance.Segna(p);
            SalentoAudio.PlayUi("horn");        // un colpo di clacson: è arrivata
        }

        /// <summary>Un posto accostato lungo la via, o sul ciglio di una strada di campagna, fra 15 e 130 metri.</summary>
        static bool Posteggio(bool ancheInVista, ref Vector3 p, ref Quaternion r)
        {
            var net = TrafficManager.Network;
            var world = SalentoWorld.Instance;
            if (net == null || Ped.Instance == null) return false;
            Vector3 io = Ped.Instance.transform.position;
            float meglio = 130f * 130f, minimo = ancheInVista ? 40f * 40f : 15f * 15f;
            int strato = Rilievo.Strato(io.x, io.z);
            bool trovato = false;
            bool Prova(Vector3 q, Vector3 verso, ref Vector3 pp, ref Quaternion rr)
            {
                float d = new Vector2(q.x - io.x, q.z - io.z).sqrMagnitude;
                if (d < minimo || d >= meglio || !world.IsOnLand(q)) return false;
                q = Rilievo.A(q);
                var giro = Quaternion.LookRotation(verso);
                // dalla parte giusta delle mura, e non sul filo
                if (Rilievo.Strato(q.x, q.z) != strato || !Rilievo.StessoPiano(q.x, q.z, strato, 3f)) return false;
                if ((!ancheInVista && TrafficManager.InVista(q)) || !TrafficManager.FitsAt(ModelloPandora, q, giro)) return false;
                meglio = d; pp = q; rr = giro;
                return true;
            }
            foreach (var sw in net.sidewalks)
            {
                if (sw.halfWidth < 2.8f || (sw.pos - io).sqrMagnitude > 150f * 150f) continue;
                for (int lato = -1; lato <= 1; lato += 2)
                {
                    Vector3 fianco = Vector3.Cross(Vector3.up, sw.dir) * lato;
                    trovato |= Prova(sw.pos + sw.dir * 6f + fianco * (sw.halfWidth - 0.55f), (sw.via.senso != 0 ? sw.via.senso > 0 : lato > 0) ? sw.dir : -sw.dir, ref p, ref r);
                }
            }
            if (trovato) return true;
            foreach (int id in net.Near(io, 130f))
            {
                var n = net.nodes[id];
                if (n.ponte || n.IsIntersection) continue;
                foreach (var e in n.edges)
                {
                    if (e.contromano) continue;
                    Vector3 verso = net.nodes[e.to].pos - n.pos;
                    verso.y = 0f;
                    if (verso.sqrMagnitude < 100f) continue;
                    verso.Normalize();
                    trovato |= Prova(n.pos + verso * 5f + Vector3.Cross(Vector3.up, verso) * Mathf.Max(1.6f, e.width * 0.5f - 0.6f), verso, ref p, ref r);
                }
            }
            return trovato;
        }

        /// <summary>L'auto che don Mimmo riparerebbe: quella che si guida o la più vicina. Null se non ce n'è.</summary>
        public static Car DaRiparare()
        {
            var ped = Ped.Instance;
            if (ped == null) return null;
            if (ped.CurrentVehicle != null) return ped.CurrentVehicle.IsWrecked ? null : ped.CurrentVehicle;
            return FindNearestCar(ped.transform.position, 25f);
        }

        public static bool Rotta(Car c) => c.Health < c.MaxHealth - 5f;

        public void RiparaQui(Car auto) => StartCoroutine(Nero("Mezz'ora dopo", "Come nuova", 30, () => { if (auto != null) auto.Repair(); }));

        /// <summary>Chilometri veri dal paese più vicino a quello scelto.</summary>
        public static float KmPerAndare(TownData a)
        {
            var w = SalentoWorld.Instance;
            var da = w.GetNearestTown(Ped.Instance.transform.position, out _);
            return da == null ? 0f : w.Projection.RealMetersBetween(da.lat, da.lon, a.lat, a.lon).magnitude / 1000f;
        }

        public void PrendiIlTaxi(TownData a)
        {
            int minuti = 8 + Mathf.RoundToInt(KmPerAndare(a) * 1.2f);
            Vector3 centro = SalentoWorld.Instance.GetTownCenter(a.id);
            StartCoroutine(Nero("Taxi di Lecce per", a.name, minuti, () =>
            {
                Vector3 p = SalentoWorld.Instance.FindFreeSpot(centro, 0.8f);
                Sposta(p, TrafficManager.LungoLaVia(p, Quaternion.identity));
            }, centro));
        }
    }
}
