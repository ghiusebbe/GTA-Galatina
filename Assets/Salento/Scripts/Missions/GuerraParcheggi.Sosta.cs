using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// L'auto nel parcheggio: chi ci sta la guida a un posto libero, protesta se la si ammacca, e quando si scende viene a chiedere i soldi.
    /// Chi non paga trova l'auto graffiata; chi paga è a posto per qualche ora.
    /// </summary>
    public partial class GuerraParcheggi
    {
        const float Attorno = 45f;                       // si accorge di chi arriva
        const float Vede = 70f;                          // e di chi scende: più in là si parcheggia gratis
        const float SeNeVa = 18f;                        // metri da dove ha chiesto i soldi, e si è capito che non si paga
        const float Voltato = 45f;                       // e metri dall'auto perché le capiti qualcosa

        Car m_auto;                                      // quella che sta guidando al posto
        MissionMarker m_cerchio;
        Vector3 m_stallo, m_chiestoQui;
        float m_salute, m_frase, m_lontano;              // m_lontano: a quanti metri si capisce che si sta andando via senza pagare
        bool m_mossa, m_fatta;
        bool m_deve, m_viene, m_chiesto;                 // c'è da pagare, sta venendo qui, l'ha chiesto
        bool m_spiega, m_tenuto;                         // viene a spiegare chi è stato; ha già detto "a te niente"
        Car m_lasciata, m_graffio, m_graffiata;          // l'auto non pagata; quella a cui sta per succedere qualcosa; quella a cui è successo

        void Accoglie(Ped me)
        {
            var car = me.CurrentVehicle;
            if (car != null && !car.IsWrecked && (Dentro(m_qui, car.transform.position) || Metri(car.transform.position, m_qui.posto) < Attorno)) { Guida(me, car); return; }
            m_mano.Su = false;
            if (m_auto != null)
            {
                var questa = m_auto;
                Molla();
                if (me.CurrentVehicle == null) Sceso(me, questa);
            }
            if (m_spiega) Spiega(me);
            else if (m_deve) Chiede(me);
        }

        void Guida(Ped me, Car car)
        {
            bool mio = m_qui.S.mio;
            float kmh = Mathf.Abs(car.Speed) * 3.6f, d = Metri(car.transform.position, m_lui.transform.position);
            if (m_auto != car)
            {
                m_auto = car;
                m_salute = car.Health;
                m_mossa = m_fatta = false;
                if (m_spiega) Fumetto(m_qui.p.padrone.vento[0].text);       // è già risalito: glielo dice da lontano
                m_deve = m_viene = m_spiega = false;
                m_frase = Time.time + 0.6f;
                if (PostoLibero(car, out m_stallo)) m_cerchio = MissionMarker.Create(Rilievo.A(m_stallo), 1.5f, MissionMarker.Kind.Activity, "Posto libero");
            }
            if (kmh > 6f) { m_mossa = true; m_fatta = false; }
            m_mano.Su = kmh > 2f && d < Attorno && !m_fatta;

            float danno = m_salute - car.Health;
            m_salute = car.Health;
            var mia = m_qui.p.mio;
            var suo = m_qui.p.padrone;
            if (danno > 3f && d < Vede) { Fumetto(mio ? mia.botta : suo.botta); m_frase = Time.time + 4f; }
            else if (kmh > 3f && Time.time > m_frase && d < Attorno) { Fumetto(mio ? mia.guida : suo.guida); m_frase = Time.time + 5f; }
            else if (m_mossa && !m_fatta && kmh < 1.5f && Dentro(m_qui, car.transform.position))
            {
                m_fatta = true;
                if (d < Attorno) Fumetto(mio ? mia.basta : suo.basta);
                m_frase = Time.time + 5f;
            }
            if (m_cerchio != null && Metri(car.transform.position, m_stallo) < 2f && kmh < 1.5f) TogliCerchio();
        }

        void Fumetto(string frase) { if (m_lui != null) SalentoChatter.Dice(m_lui, frase); }
        void Fumetto(List<string> frasi) { if (frasi.Count > 0) Fumetto(frasi[m_caso.Next(frasi.Count)]); }

        /// <summary>Lo stallo libero più comodo: davanti all'auto e non troppo vicino. Falso se è tutto pieno.</summary>
        bool PostoLibero(Car car, out Vector3 dove)
        {
            dove = default;
            if (!SalentoWorld.Instance.Stalli.TryGetValue(Parcheggi.R.citta, out var stalli)) return false;
            Vector3 qui = car.transform.position + car.transform.forward * 14f;
            var buoni = new List<Pose>();
            foreach (var s in stalli) if (Metri(s.position, qui) < 90f && Dentro(m_qui, s.position)) buoni.Add(s);
            buoni.Sort((a, b) => Piano(a.position - qui).sqrMagnitude.CompareTo(Piano(b.position - qui).sqrMagnitude));
            for (int i = 0; i < buoni.Count && i < 60; i++)
            {
                if (!TrafficManager.FitsAt(car.Model, Rilievo.A(buoni[i].position), buoni[i].rotation)) continue;
                dove = buoni[i].position;
                return true;
            }
            return false;
        }

        void TogliCerchio()
        {
            if (m_cerchio != null) Destroy(m_cerchio.gameObject);
            m_cerchio = null;
        }

        /// <summary>L'auto se n'è andata, o non c'è più nessuno a guardarla.</summary>
        void Molla()
        {
            TogliCerchio();
            m_auto = null;
            m_deve = m_viene = m_chiesto = m_spiega = false;
            if (m_mano != null) m_mano.Su = false;
        }

        void Sceso(Ped me, Car car)
        {
            if (car == null || Metri(me.transform.position, m_lui.transform.position) > Vede || !Dentro(m_qui, car.transform.position)) return;
            var s = m_qui.S;
            if (s.mio)
            {
                if (!m_tenuto) Fumetto(m_qui.p.mio.tieni);
                m_tenuto = true;
                return;
            }
            if (s.pagato > 0f || car == m_graffiata) return;
            m_lasciata = car;
            m_deve = m_viene = true;
            m_chiesto = false;
            m_lontano = Mathf.Max(Metri(me.transform.position, m_lui.transform.position), SeNeVa) + 12f;
        }

        void Chiede(Ped me)
        {
            float d = Metri(me.transform.position, m_lui.transform.position);
            if (!m_chiesto)
            {
                if (d < 2.8f && !MissionHUD.IsShowingDialogue)
                {
                    m_chiesto = true;
                    m_viene = false;
                    m_chiestoQui = me.transform.position;
                    m_scena = StartCoroutine(Dice(m_qui.p.padrone.chiede, me));
                    return;
                }
                if (d < m_lontano) return;
            }
            // va dietro per qualche passo, poi lascia perdere: ma se lo ricorda
            else if (d < SeNeVa && Metri(me.transform.position, m_chiestoQui) < SeNeVa) { m_viene = d > (m_viene ? 2.5f : 5f); return; }
            m_deve = m_viene = m_chiesto = false;
            Fumetto(m_qui.p.padrone.nonpaga);
            m_graffio = m_lasciata;
        }

        /// <summary>Si è tornati all'auto rigata: arriva lui, e la colpa è di qualcun altro.</summary>
        void Spiega(Ped me)
        {
            float d = Metri(me.transform.position, m_lui.transform.position);
            if (d > Vede) { m_spiega = m_viene = false; return; }
            if (d > 2.8f || MissionHUD.IsShowingDialogue) return;
            m_spiega = m_viene = false;
            m_scena = StartCoroutine(Dice(m_qui.p.padrone.vento, me));
        }

        void Paga(Ped me)
        {
            var r = Parcheggi.R;
            if (!Save.TrySpend(r.prezzo)) { m_scena = StartCoroutine(Dice(m_qui.p.padrone.nosordi, me)); return; }
            m_qui.S.pagato = r.valido;
            Save.Store();
            m_deve = m_viene = m_chiesto = false;
            m_graffio = null;
            SalentoAudio.PlayUi("monete");
            m_scena = StartCoroutine(Dice(m_qui.p.padrone.paga, me));
        }

        /// <summary>Quattro volte al secondo: all'auto non pagata succede qualcosa quando non la si guarda, e quando si torna lui ha la sua spiegazione.</summary>
        void GuardaGraffio(Ped me)
        {
            Vector3 io = me.transform.position;
            if (m_graffio != null)
            {
                if (m_graffio.Driver != null || m_graffio.IsWrecked) m_graffio = null;
                else if (Metri(io, m_graffio.transform.position) > Voltato && !TrafficManager.InVista(m_graffio.transform.position))
                {
                    m_graffio.Damage(m_graffio.MaxHealth * Parcheggi.R.graffio);
                    m_graffiata = m_graffio;
                    m_graffio = null;
                }
            }
            if (m_graffiata == null || m_fase != Fase.Normale || Metri(io, m_graffiata.transform.position) > 6f) return;
            if (me.CurrentVehicle != null && me.CurrentVehicle != m_graffiata) return;
            m_graffiata = null;
            Avvisa("Qualcuno ti ha rigato l'auto", 4f);
            m_spiega = m_viene = m_lui != null && !m_lui.IsDead && !m_qui.S.mio && Metri(io, m_lui.transform.position) < Vede;
        }
    }
}
