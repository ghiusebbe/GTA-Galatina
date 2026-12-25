using System.Globalization;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>Lo schermo della Gym: il pannello delle stanze, la scelta delle armi dei nemici e dei gesti, le righe con le misure.</summary>
    public partial class GymStanze
    {
        enum Pagina { Niente, Stanze, Nemici, Gesti }

        Pagina m_pagina;
        int m_quanti;
        string m_testo, m_obiettivo;
        Color m_colore;
        float m_testoFino;

        /// <summary>Un pannello della Gym è aperto: i comandi del gioco aspettano.</summary>
        public static bool Aperto => Instance != null && Instance.m_pagina != Pagina.Niente;

        /// <summary>Il nome della stanza in cui si è (o dell'ultima), per il menu di pausa.</summary>
        public string Stanza => m_qui?.nome;

        /// <summary>L'elenco delle stanze (anche dal menu di pausa, per chi gioca col pad).</summary>
        public void ApriStanze() => Apri(Pagina.Stanze);

        void Apri(Pagina quale)
        {
            m_pagina = quale;
            SalentoAudio.PlayUi("hit");
        }

        /// <summary>Una riga in alto per qualche secondo; resta anche nel log, per chi prova il gioco in automatico.</summary>
        void Di(string testo, Color colore, float secondi)
        {
            m_testo = testo;
            m_colore = colore;
            m_testoFino = Time.time + secondi;
            Debug.Log("[Gym] " + testo);
        }

        static string Uno(float v) => v.ToString("0.0", CultureInfo.InvariantCulture).Replace('.', ',');

        void OnGUI()
        {
            if (!m_pronta || PlayerController.CutsceneActive) return;
            GUI.depth = m_pagina != Pagina.Niente ? -10 : 0;
            if (m_pagina == Pagina.Stanze) { PaginaStanze(); return; }
            if (m_pagina == Pagina.Nemici) { PaginaNemici(); return; }
            if (m_pagina == Pagina.Gesti) { PaginaGesti(); return; }
            if (PlayerController.UiOpen || !Hud.Adesso) return;
            if (m_inPiedi > 0) Hud.Obiettivo(m_obiettivo, null, 0f, -1f);
            if (m_vicino != null) Hud.Invito(tastoUsa, m_vicino.testo);
            if (Time.time < m_testoFino) Hud.Avviso(Hud.Posto.Avviso, m_testo, m_colore, 32f);
        }

        void PaginaStanze()
        {
            var stanze = Gym.Leggi().stanze;
            var r = Menu.Apri("gym", 0, "La Gym", "Una stanza per ogni prova", 1100f, 900f, int.MinValue);
            Menu.Elenco(r, stanze.Count + 1, 70f);
            Gym.Stanza scelta = null;
            bool rimetti = Menu.Voce(0, "Rimetti a posto la stanza", "Mezzi, sagome, nemici, lampade, stelle e vita: " + m_qui.nome, null, Hud.Tufo);
            for (int i = 0; i < stanze.Count; i++)
            {
                var s = stanze[i];
                bool aperta = s.tappa <= Gym.TappaFatta;
                if (Menu.Voce(i + 1, s.numero == 0 ? s.nome : s.numero + ". " + s.nome, s.cosa, s == m_qui ? "Sei qui" : null, Hud.Panna, aperta)) scelta = s;
            }
            Menu.ComandoScegli();
            Menu.ComandoConferma("Vai");
            if (Menu.Comando(KeyCode.Escape, "Chiudi")) m_pagina = Pagina.Niente;
            Menu.Chiudi();
            if (rimetti) Rimetti(m_qui);
            else if (scelta != null) Vai(scelta);
        }

        void PaginaNemici()
        {
            var r = Menu.Apri("gym nemici", 0, m_quanti == 1 ? "Un nemico" : m_quanti + " nemici", "Con che cosa in mano?", 760f, 700f, int.MinValue);
            Menu.Elenco(r, Weapons.Order.Length, 70f);
            int arma = -1;
            for (int i = 0; i < Weapons.Order.Length; i++)
                if (Menu.Voce(i, Weapons.Get(Weapons.Order[i]).name, null, null, Hud.Panna)) arma = Weapons.Order[i];
            Menu.ComandoScegli();
            Menu.ComandoConferma("Chiamali");
            if (Menu.Comando(KeyCode.Escape, "Chiudi")) m_pagina = Pagina.Niente;
            Menu.Chiudi();
            if (arma >= 0) ChiamaNemici(m_quanti, arma);
        }
    }
}
