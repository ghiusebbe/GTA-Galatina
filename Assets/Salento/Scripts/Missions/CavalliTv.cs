using System.Collections;
using Salento.Core;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La corsa dei cavalli sul televisore della sala. Va avanti da sola, una corsa dopo l'altra; se ci si mette davanti (E) si sceglie
    /// chi vince e quanto puntare, e si guarda la propria corsa. Niente pannelli: quote, soldi e classifica sono nella diretta
    /// (DirettaCavalli), come in televisione. Cavalli, quote e puntate in cavalli.json; come si corre è in CorsaCavalli.
    /// </summary>
    [DefaultExecutionOrder(80)]
    public class CavalliTv : GiocoSeduto
    {
        const float Distanza = 1.35f, Accanto = 0.18f, Campo = 50f, Largo = 2.2f;      // la visuale: da quanto lontano, il posto a destra per le righe dei tasti, i metri che si devono vedere
        const float Attesa = 9f, Risultati = 3.4f;                       // secondi fra una corsa e l'altra

        CavalliRegole m_regole;
        readonly CorsaCavalli m_corsa = new CorsaCavalli();
        DirettaCavalli m_diretta;
        VoceCavalli m_voce;
        Transform m_stanza;
        Vector3 m_centro;

        int m_mio = 1, m_puntata = 2, m_puntati, m_dovuto = -1;              // cavallo scelto; indice in puntate; euro in gioco; vincita non ancora pagata (-1 = niente)
        bool m_scommette;                                                // la corsa in onda è quella di chi gioca
        float m_ora, m_prossima, m_risultatiFino;
        int m_secondi = -1;
        string m_conto = "", m_soldi = "", m_punta = "", m_premio = "", m_esito;

        protected override string Smetti => "Ti allontani";
        int Punta => m_regole.puntate[Mathf.Clamp(m_puntata, 0, m_regole.puntate.Length - 1)];

        /// <summary>Accende il televisore: il centro dello schermo nella stanza (che si guarda verso il fondo, +z) e le sue misure. Falso se manca il disegno.</summary>
        public bool Costruisci(Transform stanza, Vector3 centro, Vector2 misure)
        {
            m_regole = CavalliRegole.Leggi();
            m_diretta = new DirettaCavalli(m_regole);
            if (!m_diretta.Pronta) return false;
            m_stanza = stanza;
            m_centro = centro;
            var tv = new GameObject("Televisore cavalli").transform;
            tv.SetParent(stanza, false);
            tv.localPosition = centro - new Vector3(misure.x * 0.5f, misure.y * 0.5f, 0f);
            tv.localScale = new Vector3(misure.x / DirettaCavalli.W, misure.y / DirettaCavalli.H, 1f);
            tv.gameObject.AddComponent<MeshFilter>().sharedMesh = m_diretta.Mesh;
            var r = tv.gameObject.AddComponent<MeshRenderer>();
            r.sharedMaterial = m_diretta.Materiale;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            m_voce = new VoceCavalli(tv.gameObject, 0.6f);
            Schiera(3f);
            return true;
        }

        void OnDestroy() => m_diretta?.Butta();

        public bool CiSiGuarda => !m_seduto && !Ricercato;

        public void Guarda(Ped ped)
        {
            if (m_seduto || ped == null) return;
            Comincia(ped, Scommesse(ped));
        }

        /// <summary>Si esce dalla sala: il televisore tace.</summary>
        public void Ferma() => m_voce?.Ferma();

        // ------------------------------------------------------------------ il televisore

        void Schiera(float attesa)
        {
            m_corsa.Schiera();
            m_scommette = false;
            m_esito = null;
            m_prossima = Time.time + attesa;
            m_risultatiFino = 0f;
        }

        /// <summary>Un'altra immagine: la chiama la sala finché c'è dentro il giocatore. Da lontano ne bastano meno.</summary>
        public void Disegna()
        {
            float t = Time.time;
            if (!m_seduto && t < m_ora + 0.04f) return;
            float passo = Mathf.Min(0.1f, t - m_ora);
            m_ora = t;
            if (!m_scommette && !m_seduto)
            {
                // da sola: si aspetta, si corre, si guarda chi ha vinto
                if (m_corsa.Vince < 0) { if (t > m_prossima) m_corsa.Parte(m_regole.Estrai(), m_regole.dura); }
                else if (m_corsa.Avanza(passo)) m_risultatiFino = t + Risultati;
                else if (t > m_risultatiFino) Schiera(Attesa);
            }
            else if (m_scommette)
            {
                m_corsa.Avanza(passo);
                m_voce.Segui(m_corsa, passo);
            }

            var q = new DirettaCavalli.Quadro { mio = m_seduto || m_scommette ? m_mio : -1, tempo = t, passo = passo };
            if (q.mio >= 0)
            {
                q.sinistra = m_punta;
                q.centro = m_scommette ? null : m_soldi;
                q.destra = m_premio;
                q.esito = m_esito;
                q.festa = m_scommette && m_corsa.Vince == m_mio;
            }
            else q.centro = m_corsa.Vince < 0 ? Conto(Mathf.CeilToInt(m_prossima - t)) : m_corsa.Arrivata ? "Fra poco un'altra corsa" : "In diretta dall'ippodromo di Collemeto";
            m_diretta.Disegna(m_corsa, q);
        }

        string Conto(int secondi)
        {
            secondi = Mathf.Max(1, secondi);
            if (secondi != m_secondi) { m_secondi = secondi; m_conto = secondi == 1 ? "Si parte fra un secondo" : $"Si parte fra {secondi} secondi"; }
            return m_conto;
        }

        // ------------------------------------------------------------------ puntare

        void Update()
        {
            if (!m_seduto) return;
            var ped = Ped.Instance;
            if (Disturbato(ped)) { Via(ped); return; }
            Sfuma();
        }

        void LateUpdate()
        {
            if (!m_seduto || m_cam == null) return;
            TieniMouse();
            Vector3 dove = m_centro + new Vector3(Accanto, 0f, -Distanza) + new Vector3(Mathf.Sin(Time.time * 0.7f), Mathf.Sin(Time.time * 1.1f), 0f) * 0.004f;
            m_cam.transform.SetPositionAndRotation(m_stanza.TransformPoint(dove), m_stanza.rotation);
            m_cam.fieldOfView = Mathf.Max(Campo, 2f * Mathf.Rad2Deg * Mathf.Atan(Largo * 0.5f / (Distanza * m_cam.aspect)));     // su uno schermo stretto ci si allontana
        }

        IEnumerator Scommesse(Ped ped)
        {
            var save = MissionManager.Instance.Save;
            m_neroMeta = 1f;
            while (m_nero < 1f) yield return null;
            if (!DaInPiedi(ped)) { Via(ped); yield break; }
            Schiera(Attesa);
            Scrivi(save.money);
            m_neroMeta = 0f;
            yield return Aspetta(0.3f);

            while (true)
            {
                while (m_puntata > 0 && Punta > save.money) m_puntata--;
                bool cambiato = true;
                while (true)
                {
                    bool basta = save.money >= Punta;
                    if (cambiato)
                    {
                        Scrivi(save.money);
                        bool pad = Comandi.UsaPad;
                        Invito(basta ? "Punta " + Hud.Euro(Punta) : "Non hai neanche " + Hud.Euro(Punta), basta ? TastoConferma : KeyCode.None,
                            basta ? pad ? "Di lato: la puntata" : "Cambia puntata" : null, true, basta ? pad ? "Su e giù: chi vince" : "Scegli chi vince" : null);
                        cambiato = false;
                    }
                    yield return null;
                    if (Comandi.Giu(KeyCode.Escape)) { yield return Esci(ped); yield break; }
                    var passo = Comandi.PassoMenu();
                    if (passo.y != 0 && basta)
                    {
                        m_mio = (m_mio + passo.y + CorsaCavalli.Quanti) % CorsaCavalli.Quanti;
                        cambiato = true;
                    }
                    int nuovo = Mathf.Clamp(m_puntata + System.Math.Sign(passo.x + Rotella()), 0, m_regole.puntate.Length - 1);
                    if (nuovo != m_puntata && m_regole.puntate[nuovo] <= save.money)
                    {
                        m_puntata = nuovo;
                        cambiato = true;
                    }
                    if (cambiato) SalentoAudio.PlayUi("sfiora");
                    if (basta && Conferma && save.TrySpend(Punta)) break;
                }

                // si corre: chi vince è già deciso, e la puntata è giocata anche se ci si deve allontanare di corsa
                Zitto();
                m_puntati = Punta;
                int vince = m_regole.Estrai();
                m_dovuto = vince == m_mio ? m_regole.Paga(m_puntati, m_mio) : 0;
                m_punta = $"{Hud.Euro(m_puntati)} su {m_regole.cavalli[m_mio].nome}";
                m_esito = null;
                m_corsa.Parte(vince, m_regole.dura);
                m_scommette = true;
                while (!m_corsa.Arrivata) yield return null;
                Paga(save);
                yield return Aspetta(0.8f);
                Invito("Un'altra corsa", TastoConferma, null, true);
                while (!Conferma && !Comandi.Giu(KeyCode.Escape)) yield return null;
                bool fine = Comandi.Giu(KeyCode.Escape);
                if (fine) { yield return Esci(ped); yield break; }
                Zitto();
                Schiera(Attesa);
            }
        }

        void Scrivi(int soldi)
        {
            m_soldi = "Hai " + Hud.Euro(soldi);
            m_punta = "Punti " + Hud.Euro(Punta);
            m_premio = "Se vince prendi " + Hud.Euro(m_regole.Paga(Punta, m_mio));
        }

        /// <summary>Si paga una volta sola: all'arrivo, o quando ci si deve allontanare prima.</summary>
        void Paga(SalentoSave save)
        {
            if (m_dovuto < 0) return;
            bool vinto = m_dovuto > 0;
            save.RecordBet(m_puntati, m_dovuto);
            m_esito = vinto ? "Hai vinto " + Hud.Euro(m_dovuto) : "Hai perso " + Hud.Euro(m_puntati);
            m_dovuto = -1;
            if (vinto) m_voce.Suona("monete", 0.9f);
        }

        IEnumerator Esci(Ped ped)
        {
            Zitto();
            m_neroMeta = 1f;
            while (m_nero < 1f) yield return null;
            Via(ped);
            m_nero = 0.999f;       // si riapre da in piedi, vedi OnGUI
        }

        void Via(Ped ped)
        {
            if (MissionManager.Instance != null) Paga(MissionManager.Instance.Save);
            Ferma();
            TornaInPiedi(ped);
            Schiera(Attesa);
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
