using System.Collections;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Quello con la licenza: dopo qualche cliente dello stesso turno arriva col taxi bianco. O lo si semina, o ci si ferma e si litiga.
    /// Sul telefono poi se lo ricorda (MissionHUD.Telefono.cs). Una volta per turno.
    /// </summary>
    public partial class TassistaAbusivo
    {
        Car m_veroAuto;
        VehicleAI m_veroGuida;
        PedAI m_vero;
        MissionMarker m_veroFreccia;
        bool m_veroVisto, m_veroGiu;
        float m_veroDa, m_veroFermo;
        Car m_partito; VehicleAI m_partitoGuida;                // se n'è andato: sparisce quando nessuno guarda

        const float Seminato = 220f;

        void ArrivaVero()
        {
            m_veroVisto = true;
            m_veroGiu = false;
            m_veroDa = Time.time;
            m_veroFermo = -1f;
            m_prossimo = 0f;
            Passa(Fase.Vero);
        }

        /// <summary>Il taxi bianco spunta da una via vicina, dove non si guarda.</summary>
        bool Spunta(Ped me)
        {
            var t = Clienti.R.tassista;
            if (!TrafficManager.ArrivaDa(me.transform.position, 60f, 150f, t.auto, m_caso, out int da, out int a, out var pos, out var giro)) return false;
            m_veroAuto = Car.Create(t.auto, pos, giro);
            m_vero = PedAI.Spawn(t.model, pos + Vector3.right * 2.5f, giro);
            m_vero.gameObject.AddComponent<BountyTargetTag>();          // difendersi non è un reato
            m_vero.MyPed.EnterVehicle(m_veroAuto);
            m_veroGuida = m_veroAuto.gameObject.AddComponent<VehicleAI>();
            m_veroGuida.InitTraffic(TrafficManager.Network, da, a, m_vero.MyPed, VehicleAI.DriverProfile.Default, m_caso.Next(1, 99999));
            m_veroGuida.SetPursuit(me.transform, 0.35f);
            m_veroDa = Time.time;
            m_testo = null;
            m_veroFreccia = MissionMarker.Follow(m_veroAuto.transform, MissionMarker.Kind.Enemy);
            SalentoAudio.PlayHorn(pos);
            Avvisa("C'è uno che la licenza ce l'ha davvero");
            return true;
        }

        void GuardaVero(Ped me)
        {
            if (m_vero == null)
            {
                if (Time.time < m_prossimo) return;
                m_prossimo = Time.time + 1f;
                if (Spunta(me)) return;
                if (Time.time - m_veroDa > 12f) { m_veroVisto = false; NuovoCliente(); }        // non c'è posto: arriva dopo il prossimo
                return;
            }
            var lui = m_vero.MyPed;
            if (lui.IsDead) { FineVero("Quello col taxi è a terra"); return; }
            if (m_scena != null) return;                                // stanno litigando
            float d = Piano((m_veroGiu ? lui.transform : m_veroAuto.transform).position - me.transform.position).magnitude;
            if (m_veroGiu)
            {
                if (d > 90f) FineVero("Seminato");
                return;
            }
            if (m_veroAuto.IsWrecked || m_veroAuto.Driver != lui) { Scendi(me); return; }
            bool fermo = Mathf.Abs(m_veroAuto.Speed) < 1f;
            if (!fermo) m_veroFermo = -1f;
            else if (m_veroFermo < 0f) m_veroFermo = Time.time;
            if (d > Seminato || Time.time - m_veroDa > Clienti.R.tassista.secondi || (d > 40f && m_veroFermo > 0f && Time.time - m_veroFermo > 8f)) { FineVero("Seminato"); return; }
            if (d < 16f && Mathf.Abs(m_veroAuto.Speed) < 5f && (!me.IsInVehicle || Mathf.Abs(me.CurrentVehicle.Speed) < 3f)) Scendi(me);
        }

        void Scendi(Ped me)
        {
            m_veroGiu = true;
            m_testo = null;
            if (m_vero.MyPed.IsInVehicle) m_vero.MyPed.ExitVehicle();
            if (m_veroGuida != null) { m_veroGuida.enabled = false; Destroy(m_veroGuida); }
            m_veroGuida = null;
            if (m_veroFreccia != null) Destroy(m_veroFreccia.gameObject);
            m_veroFreccia = MissionMarker.Follow(m_vero.transform, MissionMarker.Kind.Enemy);
            m_scena = StartCoroutine(Litiga(me));
        }

        IEnumerator Litiga(Ped me)
        {
            var lui = m_vero.MyPed;
            var t = Clienti.R.tassista;
            foreach (var l in Clienti.Righe(Save.taxiLiti > 0 ? t.ancora : t.prima, true, null))
            {
                if (lui == null || lui.IsDead || lui.Health < lui.MaxHealth || (lui.transform.position - me.transform.position).sqrMagnitude > 25f * 25f) break;
                bool suo = l.speaker == "Il tassista";
                m_vero.VaiA(me.transform.position);
                MissionManager.Instance.ShowSubtitle(l);
                lui.IsTalking = suo;
                var faccia = suo ? Faccia.Of(lui) : null;
                if (faccia != null) faccia.Parla(l.text, l.Durata);
                for (float fino = Time.time + l.Durata; Time.time < fino && lui != null && !lui.IsDead && lui.Health >= lui.MaxHealth;) yield return null;
            }
            if (lui != null) lui.IsTalking = false;
            m_scena = null;
            if (m_vero != null && !lui.IsDead) m_vero.StartChasing(me);
        }

        void FineVero(string com)
        {
            Save.taxiLiti++;
            Save.tassistaOffeso = true;
            Save.Store();
            MandaVero();
            Avvisa(com);
            NuovoCliente();
        }

        /// <summary>Se ne va, in taxi o a piedi.</summary>
        void MandaVero()
        {
            if (m_veroFreccia != null) Destroy(m_veroFreccia.gameObject);
            m_veroFreccia = null;
            if (m_vero != null)
            {
                if (!m_veroGiu && m_veroGuida != null && m_vero.MyPed.IsInVehicle)
                {
                    if (m_partito != null && m_partitoGuida != null) m_partitoGuida.DestroyCar();
                    m_veroGuida.ResumeTraffic();
                    m_partito = m_veroAuto;
                    m_partitoGuida = m_veroGuida;
                }
                else
                {
                    if (!m_vero.MyPed.IsDead) m_vero.StartIdling();
                    CavalloDiRitorno.PoiVia(m_vero.gameObject);
                    if (m_veroAuto != null) ParkedVehicles.Abbandonata(m_veroAuto);
                }
            }
            m_vero = null;
            m_veroAuto = null;
            m_veroGuida = null;
        }

        string TestoVero() => m_vero == null ? "Fai un giro: qualcuno alza la mano" : m_veroGiu ? "Il tassista vuole <color=#ffdb92>spiegarsi con te</color>" : "Semina il <color=#ffdb92>taxi bianco</color>";
    }
}
