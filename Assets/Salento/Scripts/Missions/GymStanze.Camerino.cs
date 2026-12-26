using System.Collections.Generic;
using System.Linq;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// La Gym: il camerino. Tutti i personaggi di personaggi.json in fila, un manichino per ogni vestito di Uccio, e i bottoni: vestirsi, giocare con
    /// Gino, far fare a tutti lo stesso gesto (anche quelli dei dialoghi) o la stessa camminata, dare a tutti lo stesso corpo, cambiare l'ora e il tempo.
    /// </summary>
    public partial class GymStanze
    {
        class Persona { public Gym.Persona dati; public Ped ped; public bool messa; public Andatura sua; }

        const float Passetto = 0.55f;       // secondi avanti, e poi altrettanti indietro: meno di un metro, sul gradone ci si sta
        static readonly float[] s_ore = { 10f, 13f, 19.5f, 23f };
        static readonly string[] s_tempo = { "sereno", "scirocco", "nuvoloso", "temporale" };       // SalentoAtmosphere.Weather
        /// <summary>I gesti: come si chiamano nel pannello, e lo stato del controller (Editor/PersonaAnimator.cs).</summary>
        static readonly (string nome, string stato)[] s_gesti =
        {
            ("Fermi", "A piedi"), ("Due passi avanti e indietro", null), ("Telefonano", "Telefono"), ("A braccia conserte", "Braccia"), ("Fumano", "Fuma"),
            ("Parlano con le mani", "Gesticola"), ("Si guardano attorno", "Guarda"), ("Si riparano", "Riparati"), ("Arrabbiati", "Arrabbiato"), ("Tristi", "Triste"),
            ("Disperati", "Disperato"), ("Ridono", "Ride"), ("Implorano", "Implora"), ("Dicono di no", "No"), ("Dicono di sì", "Si"), ("Scrollano le spalle", "Spallucce"),
            ("Sorpresi", "Sorpreso"), ("Accovacciati", "Accovacciato"), ("Calcio", "Calcio"), ("Gancio", "Gancio"), ("Mazzata", "Mazzata"), ("Capriola", "Rotola"), ("Cadono a terra", "Atterrato"),
        };

        static GestoDialogo[] s_discorsi;                             // quelli di gesti.json; le donne fanno la loro versione

        readonly List<Persona> m_persone = new List<Persona>();
        Gym.Stanza m_camerino;
        const float Camminata = 10f;        // secondi sul posto con l'andatura scelta
        float m_passeggioDa = -1f, m_camminanoFino = -1f;
        int m_cheTempo;

        void BottoneCamerino(string quale, Vector3 p)
        {
            if (quale.StartsWith("vestito_"))
            {
                string id = quale.Substring(8);
                string nome = System.Array.Find(Looks.UccioOutfits, o => o.id == id).label;
                Metti(p, 1.4f, "Mettiti: " + nome, () =>
                {
                    if (Looks.PlayerModel != 0) { Di("Sei Gino: i vestiti sono di Uccio", Hud.Rosso, 4f); return; }
                    if (!Looks.SetPlayerOutfit(id)) { Di("Il vestito «" + nome + "» non si carica", Hud.Rosso, 5f); return; }
                    var save = MissionManager.Instance.Save;
                    save.uccioOutfit = id;
                    save.Store();
                    Di("Addosso: " + nome, Hud.Verde, 3f);
                });
                return;
            }
            switch (quale)
            {
                case "gesti": Metti(p, 1.4f, "Fai fare un gesto a tutti", () => Apri(Pagina.Gesti)); break;
                case "gino":
                    Metti(p, 1.4f, "Uccio o Gino", () =>
                    {
                        Looks.SetPlayerCharacter(Looks.PlayerModel == 0 ? 7 : 0);
                        Di("Adesso sei " + Looks.PlayerName, Hud.Verde, 3f);
                    });
                    break;
                case "ora":
                    Metti(p, 1.4f, "Cambia l'ora", () =>
                    {
                        float ora = SalentoAtmosphere.Instance.Hours;
                        int i = System.Array.FindIndex(s_ore, o => o > ora + 0.1f);
                        Ora(s_ore[Mathf.Max(0, i)]);
                        Di("Sono le " + Orologio(s_ore[Mathf.Max(0, i)]) + ", in tutta la Gym", Hud.Verde, 4f);
                    });
                    break;
                case "tempo":
                    Metti(p, 1.4f, "Cambia il tempo", () =>
                    {
                        m_cheTempo = (m_cheTempo + 1) % s_tempo.Length;
                        SalentoAtmosphere.SetWeather((SalentoAtmosphere.Weather)m_cheTempo, true);
                        Di("Tempo: " + s_tempo[m_cheTempo] + ", in tutta la Gym", Hud.Verde, 4f);
                    });
                    break;
            }
        }

        static void Ora(float ora)
        {
            int minuti = Mathf.RoundToInt(ora * 60f);
            SalentoGame.SetHour(minuti / 60 % 24, minuti % 60);
        }

        static string Orologio(float ora) => Mathf.FloorToInt(ora) + ":" + Mathf.RoundToInt((ora - Mathf.Floor(ora)) * 60f).ToString("00");

        /// <summary>Uno per fotogramma quando ci si avvicina (sono più di settanta, ognuno col suo modello), via tutti quando si è lontani.</summary>
        void MettiPersone(Vector3 io)
        {
            if (m_camerino == null) m_camerino = Gym.Trova("camerino");
            if (!m_camerino.Dentro(io, 60f)) TogliPersone();
            else if (m_camerino.Dentro(io, 30f))
                foreach (var p in m_persone)
                {
                    if (p.messa) continue;
                    p.messa = true;
                    string addosso = Looks.CurrentUccioOutfit;
                    if (!string.IsNullOrEmpty(p.dati.v)) Looks.CurrentUccioOutfit = p.dati.v;      // Looks veste Uccio con quello che c'è scritto qui
                    p.ped = Ped.Spawn(p.dati.model, Gym.V(p.dati.p) + Vector3.up * 0.05f, Quaternion.Euler(0f, p.dati.r, 0f), Mathf.Max(1, p.dati.model));
                    Looks.CurrentUccioOutfit = addosso;
                    p.sua = p.ped.Andatura;
                    break;
                }
            Passeggiano();
        }

        void TogliPersone()
        {
            foreach (var p in m_persone)
            {
                if (p.ped != null) Destroy(p.ped.gameObject);
                p.ped = null;
                p.messa = false;
            }
            m_passeggioDa = m_camminanoFino = -1f;
        }

        void RimettiCamerino()
        {
            TogliPersone();
            Ora(s_ore[0]);
            m_cheTempo = 0;
            SalentoAtmosphere.SetWeather(SalentoAtmosphere.Weather.Sereno, true);
        }

        void TuttiFanno(string stato)
        {
            m_pagina = Pagina.Niente;
            m_passeggioDa = stato == null ? Time.time : -1f;
            FermaCammino();
            foreach (var p in m_persone)
            {
                if (p.ped == null || p.ped.IsDead) continue;
                p.ped.Movement = Vector3.zero;
                p.ped.Gesto(Gesti.Per(stato, p.ped.Donna) ?? "A piedi");
            }
        }

        /// <summary>Tutti con la stessa andatura (null = ognuno la sua): camminano sul posto, poi restano fermi come sta fermo chi cammina così.</summary>
        void TuttiCamminano(bool ognunoLaSua, Andatura a)
        {
            TuttiFanno("A piedi");
            m_camminanoFino = Time.time + Camminata;
            foreach (var p in m_persone)
            {
                if (p.ped == null || p.ped.IsDead || p.ped.Animatore == null) continue;
                p.ped.Andatura = ognunoLaSua ? p.sua : a;
                p.ped.enabled = false;                                // se no Ped rimette la velocità a zero
                p.ped.Animatore.SetFloat("Speed", 1.6f);
            }
        }

        /// <summary>Tutti con quella corporatura, al massimo che può uscire (null = ognuno la sua). Cambia solo chi ha le forme del corpo: passanti, scagnozzi, carabinieri.</summary>
        void TuttiColCorpo(Corporatura c)
        {
            foreach (var p in m_persone)
            {
                var aspetto = p.ped != null ? p.ped.transform.Find("Aspetto") : null;
                if (c == null) Corpo.Torna(aspetto); else Corpo.Metti(aspetto, c, Vector4.one, false);
            }
        }

        void FermaCammino()
        {
            m_camminanoFino = -1f;
            foreach (var p in m_persone) if (p.ped != null) p.ped.enabled = true;
        }

        /// <summary>Avanti, poi indietro, poi di nuovo girati come prima.</summary>
        void Passeggiano()
        {
            if (m_camminanoFino > 0f && Time.time > m_camminanoFino) FermaCammino();
            if (m_passeggioDa < 0f) return;
            float t = Time.time - m_passeggioDa;
            bool fermi = t > 2f * Passetto;
            foreach (var p in m_persone)
            {
                if (p.ped == null || p.ped.IsDead) continue;
                Vector3 avanti = Quaternion.Euler(0f, p.dati.r, 0f) * Vector3.forward, verso = t > Passetto && !fermi ? -avanti : avanti;
                p.ped.IsWalkOn = true;
                p.ped.Heading = verso;
                p.ped.Movement = fermi ? Vector3.zero : verso;
            }
            if (fermi) m_passeggioDa = -1f;
        }

        void PaginaGesti()
        {
            var r = Menu.Apri("gym gesti", 0, "Gesti, andature e corpi", "Lo fanno tutti insieme", 760f, 820f, int.MinValue);
            var andature = Andature.Tutte;
            var corpi = CharacterCatalog.Corporature;
            var discorsi = s_discorsi ??= Gesti.Tutti.Where(g => !g.DiDonna && g.chi != "posa" && g.chi != "fermo").ToArray();
            int primaAndatura = s_gesti.Length + 1;                   // prima c'è "ognuno la sua"
            int primoDiscorso = primaAndatura + andature.Count;
            int primoCorpo = primoDiscorso + discorsi.Length + 1;     // prima c'è "ognuno il suo"
            Menu.Elenco(r, primoCorpo + corpi.Count, 60f);
            int scelto = -1;
            for (int i = 0; i < s_gesti.Length; i++) if (Menu.Voce(i, s_gesti[i].nome, null, null, Hud.Panna)) scelto = i;
            if (Menu.Voce(s_gesti.Length, "Camminano: ognuno come sa", null, null, Hud.Panna)) scelto = s_gesti.Length;
            for (int i = 0; i < andature.Count; i++) if (Menu.Voce(primaAndatura + i, "Camminano: " + andature[i].nome, null, null, Hud.Panna)) scelto = primaAndatura + i;
            for (int i = 0; i < discorsi.Length; i++) if (Menu.Voce(primoDiscorso + i, (discorsi[i].chi == "attesa" ? "Mentre aspettano: " : "Nei dialoghi: ") + discorsi[i].nome, null, null, Hud.Panna)) scelto = primoDiscorso + i;
            if (Menu.Voce(primoCorpo - 1, "Corpo: ognuno il suo", null, null, Hud.Panna)) scelto = primoCorpo - 1;
            for (int i = 0; i < corpi.Count; i++) if (Menu.Voce(primoCorpo + i, "Corpo: " + corpi[i].nome, null, null, Hud.Panna)) scelto = primoCorpo + i;
            Menu.ComandoScegli();
            Menu.ComandoConferma("Fallo fare");
            if (Menu.Comando(KeyCode.Escape, "Chiudi")) m_pagina = Pagina.Niente;
            Menu.Chiudi();
            if (scelto >= primoCorpo - 1) { m_pagina = Pagina.Niente; TuttiColCorpo(scelto >= primoCorpo ? corpi[scelto - primoCorpo] : null); }
            else if (scelto >= primoDiscorso) TuttiFanno(discorsi[scelto - primoDiscorso].id);
            else if (scelto >= primaAndatura) TuttiCamminano(false, andature[scelto - primaAndatura]);
            else if (scelto == s_gesti.Length) TuttiCamminano(true, null);
            else if (scelto >= 0) TuttiFanno(s_gesti[scelto].stato);
        }
    }
}
