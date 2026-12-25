using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Le slot "La Taranta d'Oro" della sala: ci si siede sullo sgabello, si sceglie la puntata e si tira la leva. Niente pannelli: soldi,
    /// puntata e vincita sono sui display della macchina, i premi sul vetro. Anche i clienti della sala ci giocano. Il modello, i rulli e
    /// le luci sono in SlotTaranta.Scena.cs; premi e probabilità in SlotRegole (slot.json).
    /// </summary>
    [DefaultExecutionOrder(80)]
    public partial class SlotTaranta : GiocoSeduto
    {
        const float Sgabello = 0.56f, Rialzo = 0.13f, Ripiano = 0.90f;      // il centro dello sgabello dal filo del ripiano; quanto è più alto di una sedia

        SlotRegole m_regole;
        Macchina m_mia;                          // quella dove gioca il giocatore
        int m_puntata = 1, m_dovuto = -1;        // indice in puntate; vincita già decisa e non ancora pagata (-1 = i rulli sono fermi)

        // ------------------------------------------------------------------ chi ci gioca

        /// <summary>La macchina libera più vicina a questo punto della stanza; -1 se sono tutte occupate o lontane.</summary>
        int Libera(Vector3 p)
        {
            int meglio = -1;
            float d = 1.4f;
            for (int i = 0; i < m_macchine.Count; i++)
            {
                if (m_macchine[i].chi != null) continue;
                float q = Vector3.Distance(p, m_macchine[i].radice.TransformPoint(new Vector3(0f, 0f, -Sgabello)));
                if (q < d) { d = q; meglio = i; }
            }
            return meglio;
        }

        public bool CiSiSiede(Vector3 p) => !m_seduto && !Ricercato && Libera(p) >= 0;

        public void Siediti(Ped ped)
        {
            int i = Libera(ped.transform.position);
            if (m_seduto || i < 0) return;
            m_mia = m_macchine[i];
            m_dovuto = -1;
            Comincia(ped, Giocata(ped));
        }

        /// <summary>Un cliente della sala si siede a questa macchina e gioca per conto suo. Falso se il suo scheletro non sa sedersi.</summary>
        public bool Cliente(Ped ped, int quale)
        {
            var m = m_macchine[quale];
            if (ped == null || m.chi != null) return false;
            var p = PosaCarte.Siedi(ped, Sedile(m), m.radice.rotation);
            if (p == null) return false;
            p.Piano = m.radice.position.y + Ripiano;
            p.Guarda = m.Mondo(s_finestra);
            m.chi = p; m.ped = ped; m.vita = ped.Health;
            m.prossima = Time.time + Random.Range(1f, 6f);
            m.soldi = Random.Range(4, 60) * 5;
            m.punta = m_regole.puntate[Random.Range(0, 3)];
            m.Scrivi(m.soldi, m.punta, 0);
            return true;
        }

        Vector3 Sedile(Macchina m) => m.Mondo(new Vector3(0f, Rialzo, -Sgabello));

        /// <summary>La sala si svuota: le macchine tornano libere (i clienti li toglie chi li ha messi).</summary>
        public void Svuota()
        {
            foreach (var m in m_macchine) { if (m.corso != null) StopCoroutine(m.corso); m.Ferma(); m.chi = null; m.ped = null; m.corso = null; }
        }

        void Update()
        {
            Luci();
            foreach (var m in m_macchine)
            {
                if (m.chi == null) continue;
                bool scappa = m.ped == null || m.ped.IsDead || m.ped.Health < m.vita - 0.5f || Ricercato;
                if (scappa)
                {
                    if (m.corso != null) StopCoroutine(m.corso);
                    m.corso = null;
                    m.Ferma();
                    if (m.ped != null) m.chi.Alzati(false);
                    m.chi = null; m.ped = null;
                }
                else if (m.corso == null && Time.time > m.prossima && m.soldi >= m.punta) m.corso = StartCoroutine(GiocaDaSe(m));
            }
            if (!m_seduto) return;
            var ped = Ped.Instance;
            if (Disturbato(ped)) { InPiedi(ped); return; }
            Sfuma();
        }

        void LateUpdate()
        {
            if (!m_seduto || m_cam == null || m_io == null) return;
            TieniMouse();
            MuoviCamera(Time.deltaTime);
        }

        // ------------------------------------------------------------------ una giocata

        IEnumerator Giocata(Ped ped)
        {
            var save = MissionManager.Instance.Save;
            var m = m_mia;
            m_neroMeta = 1f;
            while (m_nero < 1f) yield return null;
            if (!AlPosto(ped, Sedile(m), m.radice.rotation)) { InPiedi(ped); yield break; }
            m_io.Testa(false);
            m_io.Piano = m.radice.position.y + Ripiano;
            m_io.Guarda = m.Mondo(s_finestra);
            ScegliCamera(m);
            m.Scrivi(save.money, Punta, 0);
            m_neroMeta = 0f;
            yield return Aspetta(0.5f);

            while (true)
            {
                while (m_puntata > 0 && Punta > save.money) m_puntata--;
                bool cambiato = true;
                while (true)
                {
                    bool basta = save.money >= Punta;
                    if (cambiato)
                    {
                        m.Scrivi(save.money, Punta, m.vinto);
                        Invito(basta ? "Tira la leva" : $"Non hai neanche {Punta} euro", basta ? TastoConferma : KeyCode.None, basta ? "Cambia puntata" : null, true);
                        cambiato = false;
                    }
                    yield return null;
                    if (Comandi.Giu(KeyCode.Escape)) { yield return Esci(ped); yield break; }
                    int passo = Comandi.PassoMenu().x + Rotella();
                    if (Comandi.Giu(KeyCode.A)) passo = -1; else if (Comandi.Giu(KeyCode.D)) passo = 1;
                    int nuovo = Mathf.Clamp(m_puntata + System.Math.Sign(passo), 0, m_regole.puntate.Length - 1);
                    if (nuovo != m_puntata && m_regole.puntate[nuovo] <= save.money)
                    {
                        m_puntata = nuovo;
                        cambiato = true;
                        SalentoAudio.PlayUi("sfiora");
                    }
                    if (basta && Conferma && save.TrySpend(Punta)) break;
                }
                Zitto();
                m_dovuto = m_regole.Estrai(Punta, m.uscita);
                m.Scrivi(save.money, Punta, 0);
                yield return Tira(m, m_io, true);
                Paga(save);
                yield return Festa(m, save.money, true);
            }
        }

        int Punta => m_regole.puntate[Mathf.Clamp(m_puntata, 0, m_regole.puntate.Length - 1)];

        /// <summary>Il risultato si conosce da quando si tira la leva: si paga una volta sola, anche se ci si deve alzare di corsa.</summary>
        void Paga(SalentoSave save)
        {
            if (m_dovuto < 0) return;
            save.RecordBet(Punta, m_dovuto);
            m_ultima = m_dovuto;
            m_dovuto = -1;
        }

        IEnumerator Esci(Ped ped)
        {
            Zitto();
            m_neroMeta = 1f;
            while (m_nero < 1f) yield return null;
            InPiedi(ped);
            m_nero = 0.999f;       // si riapre da in piedi, vedi OnGUI
        }

        void InPiedi(Ped ped)
        {
            if (MissionManager.Instance != null) Paga(MissionManager.Instance.Save);
            if (m_mia != null) { m_mia.Ferma(); m_mia.Scrivi(0, 0, 0); }
            m_mia = null;
            TornaInPiedi(ped);
        }

        IEnumerator GiocaDaSe(Macchina m)
        {
            m.soldi -= m.punta;
            int vince = m_regole.Estrai(m.punta, m.uscita);
            m.Scrivi(m.soldi, m.punta, 0);
            yield return Tira(m, m.chi, false);
            m.vinto = vince;
            m.soldi += vince;
            yield return Festa(m, m.soldi, false);
            m.prossima = Time.time + Random.Range(2f, 9f);
            m.corso = null;
        }

        void OnGUI()
        {
            if (!Hud.Adesso) return;
            if (m_seduto) Suggerimenti();
            else if (m_nero > 0f && Event.current.type == EventType.Repaint) m_nero = Mathf.Max(0f, m_nero - Time.deltaTime * 4f);
            if (m_nero > 0f) Buio();
        }
    }
}
