using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il menu di pausa (Esc, Start sul pad): ferma il tempo e i suoni, fa vedere dove si è arrivati e tiene le opzioni. Da qui si aprono
    /// mappa e diario, che chiudendosi tornano qui. Il telaio è in <see cref="Menu"/>, le scelte sono in <see cref="Opzioni"/>.
    /// </summary>
    public partial class MissionHUD
    {
        static readonly string[] s_schedePausa = { "Partita", "Opzioni", "Comandi" };
        enum Conferma { Niente, Abbandona, Gym, Esci }

        bool m_pausa, m_gymNo;
        int m_schedaPausa;
        Conferma m_sicuro;      // premuto una volta: aspetta la seconda
        float m_sicuroDa;

        // quello che si legge a destra: si guarda una volta sola, quando il gioco si ferma
        string m_qui, m_quiNome, m_quiDialetto, m_quiOra, m_quiStoria, m_quiSecondarie, m_quiTamburelli, m_quiMissione, m_quiAdesso;
        Texture2D m_quiLogo;

        /// <summary>Si può mettere in pausa: si sta giocando, e niente altro tiene lo schermo.</summary>
        bool PausaPossibile(Ped ped) => !m_apertura && !FermoAFineMissione && ped != null && !ped.IsDead && !SalentoGame.InArresto && !OfficinaGarage.Buio && !SalaSlotInterno.Buio
            && SalentoWorld.Instance != null && SalentoWorld.Instance.IsBuilt && MissionManager.Instance != null;

        void MettiPausa(bool si)
        {
            if (m_pausa == si) return;
            m_pausa = si;
            Time.timeScale = si ? 0f : 1f;
            AudioListener.pause = si;
            m_schedaPausa = 0;
            m_sicuro = Conferma.Niente;
            m_gymNo = false;
            if (si) GuardaDoveSiamo();
            else PlayerPrefs.Save();
        }

        void GuardaDoveSiamo()
        {
            var world = SalentoWorld.Instance;
            var mm = MissionManager.Instance;
            Vector3 p = Ped.Instance.transform.position;
            m_qui = SalentoMinimap.Dove(new Vector2(p.x, p.z), 25f, true);
            m_quiLogo = null;
            m_quiNome = m_qui;
            m_quiDialetto = null;
            var town = world.GetNearestTown(p, out _);
            if (town != null && world.FuoriPaese(town, p) < 40f)
            {
                Vector3 dalCentro = p - world.GetTownCenter(town.id);
                var f = town.Frazione(new Vector2(dalCentro.x, dalCentro.z));
                m_quiNome = f != null ? f.name : town.name;
                m_quiDialetto = f != null ? f.dialectName : town.dialectName;
                m_quiLogo = LoadLogo(f != null ? f.id : town.id);
            }
            if (Gym.Attiva) (m_quiNome, m_qui, m_quiDialetto, m_quiLogo) = ("La Gym", GymStanze.Instance != null ? GymStanze.Instance.Stanza : null, null, null);
            if (m_qui == m_quiNome) m_qui = null;
            if (m_quiDialetto == m_quiNome) m_quiDialetto = null;
            m_quiOra = SalentoAtmosphere.Instance != null ? SalentoAtmosphere.Instance.TimeFormatted : null;

            int storia = 0, fatte = 0, secondarie = 0, secondarieFatte = 0;
            var missione = mm.ActiveMission;
            foreach (var m in mm.Missions)
            {
                bool fatta = mm.Save.IsCompleted(m.id);
                if (missione == null && !m.IsSide && !fatta && mm.IsAvailable(m)) missione = m;
                if (m.IsSide) { secondarie++; if (fatta) secondarieFatte++; }
                else { storia++; if (fatta) fatte++; }
            }
            m_quiStoria = $"{fatte} di {storia}";
            m_quiSecondarie = $"{secondarieFatte} di {secondarie}";
            // la missione in corso e che cosa c'è da fare, o la prossima della storia e chi la dà
            m_quiMissione = missione?.title;
            m_quiAdesso = missione == null ? null
                : missione == mm.ActiveMission ? mm.CurrentObjective
                : "È la prossima della storia" + (string.IsNullOrEmpty(missione.giver) ? "" : ": te la dà " + missione.giver);
            var acts = SalentoActivities.Instance;
            m_quiTamburelli = acts != null ? $"{mm.Save.collectibles.Count} di {acts.Collectibles.Count}" : null;
            if (Gym.Attiva) m_quiStoria = m_quiSecondarie = m_quiTamburelli = null;
        }

        void Pausa(MissionManager mm)
        {
            var r = Menu.Apri("pausa", m_schedaPausa, "Pausa", "Fermate nu picca", 1300f, 900f, mm.Save.money);
            int scheda = Menu.Schede(ref r, s_schedePausa, m_schedaPausa);
            switch (m_schedaPausa)
            {
                case 0: PaginaPartita(mm, r, ref scheda); break;
                case 1: PaginaOpzioni(r); break;
                default: PaginaComandi(r); break;
            }
            if (scheda != m_schedaPausa) m_sicuro = Conferma.Niente;
            bool chiudi = Menu.Comando(KeyCode.Escape, "Riprendi");
            if (m_schedaPausa == 1) Menu.Messaggio(Spiega(Menu.Scelta));
            else if (m_schedaPausa == 2 && Tocco.Mostra) Menu.Messaggio(ColTocco);
            else if (m_gymNo) Menu.Messaggio("Il gioco non riesce a riaprirsi da solo.");
            else if (m_sicuro != Conferma.Niente)
                Menu.Messaggio(mm.ActiveMission != null ? "Quello che hai fatto in questa missione si perde." : "Soldi, armi e missioni finite sono già salvati.");
            Menu.Chiudi();
            m_schedaPausa = scheda;
            if (chiudi) MettiPausa(false);
        }

        // ------------------------------------------------------------------ partita

        void PaginaPartita(MissionManager mm, Rect r, ref int scheda)
        {
            float u = Hud.U, alta = Mathf.Min(86f * u, r.height / 7f), spazio = 10f * u;
            var voce = new Rect(r.x, r.y, Mathf.Min(520f * u, r.width * 0.46f), alta - spazio);
            bool scena = PlayerController.CutsceneActive;      // in mezzo a una scena si può solo riprendere, regolare e uscire
            int n = Menu.Prossima, scelta = Menu.Scelta;

            bool Riga(string nome, string sotto, Color colore, bool attiva = true)
            {
                bool premuta = Menu.Voce(voce, true, nome, sotto, null, colore, attiva);
                voce.y += alta;
                return premuta;
            }

            bool riprendi = Riga("Riprendi", "Si torna a giocare", Hud.Panna);
            if (Gym.Attiva)
            {
                if (Riga("Le stanze", scena ? "Dopo la scena" : "Scegli dove andare o rimetti a posto", Hud.Panna, !scena)) { riprendi = true; GymStanze.Instance.ApriStanze(); }
            }
            else if (Riga("Mappa grande", scena ? "Dopo la scena" : "Strade, attività e segnaposto", Hud.Panna, !scena) && SalentoMinimap.Instance != null) SalentoMinimap.Instance.ApriMappa();
            if (Riga("Diario", scena ? "Dopo la scena" : "Storia, tamburelli, vestiti e numeri", Hud.Panna, !scena)) m_journal = true;
            if (Riga("Opzioni", "Volumi, visuale e schermo", Hud.Panna)) scheda = 1;
            int abbandona = -1;
            if (mm.ActiveMission != null)
            {
                abbandona = Menu.Prossima - n;
                if (Riga(m_sicuro == Conferma.Abbandona ? "Sì, abbandona" : "Abbandona la missione", scena ? "Dopo la scena" : mm.ActiveMission.title, Hud.Panna, !scena)
                    && Sicuro(Conferma.Abbandona))
                {
                    mm.AbortMission();
                    riprendi = true;
                }
            }
            // la Gym è un'altra mappa: per entrare e uscire il gioco si chiude e si riapre
            int gym = Menu.Prossima - n;
            if (Riga(m_sicuro == Conferma.Gym ? (Gym.Attiva ? "Sì, torna" : "Sì, vai") : Gym.Attiva ? "Torna al Salento" : "Gym: le stanze di prova", "Il gioco si chiude e si riapre", Hud.Panna)
                && Sicuro(Conferma.Gym) && !Gym.Riavvia(!Gym.Attiva)) m_gymNo = true;
            int esci = Menu.Prossima - n;
            if (Riga(m_sicuro == Conferma.Esci ? "Sì, esci" : "Esci dal gioco", "La partita si salva da sola", Hud.Panna) && Sicuro(Conferma.Esci)) EsciDalGioco();
            // chi si sposta su un'altra voce ci ha ripensato
            if (Hud.Adesso && (m_sicuro == Conferma.Esci && scelta != esci || m_sicuro == Conferma.Abbandona && scelta != abbandona || m_sicuro == Conferma.Gym && scelta != gym)) m_sicuro = Conferma.Niente;

            DoveSiamo(Rect.MinMaxRect(voce.xMax + 44f * u, r.y, r.xMax, r.yMax));
            Menu.ComandoScegli();
            Menu.ComandoConferma(m_sicuro != Conferma.Niente ? "Conferma" : "Apri");
            if (riprendi) MettiPausa(false);
        }

        /// <summary>Vero alla seconda volta; un doppio clic vale per una.</summary>
        bool Sicuro(Conferma cosa)
        {
            if (m_sicuro == cosa && Time.unscaledTime - m_sicuroDa > 0.35f) { m_sicuro = Conferma.Niente; return true; }
            if (m_sicuro != cosa) m_sicuroDa = Time.unscaledTime;
            m_sicuro = cosa;
            return false;
        }

        static void EsciDalGioco()
        {
            PlayerPrefs.Save();
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        /// <summary>A destra: il logo del paese dove ci si è fermati, la missione in corso e a che punto è la partita.</summary>
        void DoveSiamo(Rect r)
        {
            if (!Hud.Adesso) return;
            float u = Hud.U, y = r.y;
            if (m_quiLogo != null)
            {
                float largo = Mathf.Min(r.width, 520f * u), alto = largo * m_quiLogo.height / m_quiLogo.width, massimo = 176f * u;
                if (alto > massimo) { largo *= massimo / alto; alto = massimo; }
                GUI.DrawTexture(new Rect(r.center.x - largo * 0.5f, y + (massimo - alto) * 0.5f, largo, alto), m_quiLogo);
                y += massimo + 8f * u;
            }
            else
            {
                y += 30f * u;
                if (m_quiDialetto != null) Hud.Riga(m_quiDialetto, r.center.x, y, 35f * u, Hud.Rosso, 0.5f, Hud.Mano.Penna);
                float cap = 46f * u;
                cap = Mathf.Min(cap, cap * r.width / Mathf.Max(1f, Hud.LargaScritta(m_quiNome, cap)));
                Hud.Scritta(m_quiNome, r.center.x, y + 18f * u + cap, cap, Hud.Tufo, 0.5f);
                y += 154f * u;
            }
            if (m_qui != null) Hud.Testo(m_qui, new Rect(r.x, y, r.width, 34f * u), 27f * u, Menu.Tenue, TextAnchor.MiddleCenter);
            y += (m_qui != null ? 48f : 18f) * u;

            float alta = 46f * u;
            void Dato(string nome, string valore)
            {
                if (valore == null) return;
                Menu.Dato(new Rect(r.x, y, r.width, alta), nome, valore, Hud.Tufo);
                y += alta;
            }
            Dato("Ora", m_quiOra);
            Dato("Missioni della storia", m_quiStoria);
            Dato("Missioni secondarie", m_quiSecondarie);
            Dato("Tamburelli", m_quiTamburelli);
            y += 14f * u;

            if (m_quiMissione == null) return;
            Hud.Testo(m_quiMissione, new Rect(r.x, y, r.width, 40f * u), 31f * u, Hud.Rosso, TextAnchor.MiddleLeft, Hud.Mano.Penna);
            y += 42f * u;
            if (!string.IsNullOrEmpty(m_quiAdesso) && r.yMax - y > 30f * u)
                Hud.Testo(Comandi.Testo(m_quiAdesso), Rect.MinMaxRect(r.x, y, r.xMax, r.yMax), 26f * u, Hud.Panna, TextAnchor.UpperLeft, Hud.Mano.Forte, true);
        }

        // ------------------------------------------------------------------ opzioni

        static readonly (Opzioni.Voce voce, string nome, string spiega, string[] valori)[] s_opzioni =
        {
            (Opzioni.Voce.Generale, "Tutto", "Il volume di tutto il gioco", null),
            (Opzioni.Voce.Radio, "Radio", "La musica e gli speaker in macchina", null),
            (Opzioni.Voce.Effetti, "Effetti", "Motori, spari, sirene, passi e menu", null),
            (Opzioni.Voce.Ambiente, "Ambiente", "Cicale, mare, pioggia e fontane", null),
            (Opzioni.Voce.Mouse, "Mouse", "Quanto corre la visuale col mouse", null),
            (Opzioni.Voce.Levetta, "Levetta del pad", "Quanto corre la visuale col pad", null),
            (Opzioni.Voce.Contrario, "Su e giù", "Al contrario: spingi avanti e guardi in basso", new[] { "Normale", "Contrario" }),
            (Opzioni.Voce.Scossa, "Scossa", "Quanto trema la visuale quando spari", new[] { "Niente", "Poca", "Normale" }),
        };
        static readonly string[] s_nitidezze = { "Da PS2", "Normale", "Nitida" };

        static string Spiega(int voce) => voce < s_opzioni.Length ? (Tocco.Attivo && s_opzioni[voce].voce == Opzioni.Voce.Mouse ? "Quanto corre la visuale quando trascini il dito" : s_opzioni[voce].spiega)
            : voce == s_opzioni.Length ? (Application.isMobilePlatform ? "Sul telefono il gioco è sempre a tutto schermo" : "Oppure il gioco in una finestra")
            : voce == s_opzioni.Length + 1 ? "Più è nitida, più il computer lavora"
            : "Volumi, visuale e nitidezza di quando hai cominciato";

        void PaginaOpzioni(Rect r)
        {
            Menu.InFila();
            float u = Hud.U, stacco = 44f * u, larga = (r.width - stacco) * 0.5f, titolo = 46f * u, alta = Mathf.Min(66f * u, (r.height - 2f * titolo - 10f * u) / 6f);
            Rect Posto(int colonna, int riga, float sopra) => new Rect(r.x + colonna * (larga + stacco), r.y + sopra + riga * alta, larga, alta - 8f * u);
            void Titolo(string testo, int colonna, float y) { if (Hud.Adesso) Hud.Riga(testo, r.x + colonna * (larga + stacco) + 4f * u, y + 32f * u, 32f * u, Hud.Rosso, 0f, Hud.Mano.Penna); }

            Titolo("Suoni", 0, r.y);
            Titolo("Visuale", 1, r.y);
            for (int i = 0; i < s_opzioni.Length; i++)
            {
                var o = s_opzioni[i];
                if (o.voce == Opzioni.Voce.Mouse && Tocco.Attivo) o.nome = "Dito";      // col tocco la visuale la gira il dito, e corre quanto dice questa voce
                Opzione(Posto(i / 4, i % 4, titolo), o);
            }

            float sotto = titolo + 4f * alta + 10f * u;
            Titolo("Schermo", 0, r.y + sotto);
            bool intero = Screen.fullScreen;
            // sul telefono non c'è una finestra: la voce si legge e basta
            if (Menu.Regola(Posto(0, 0, sotto + titolo), "Schermo intero", intero ? "Sì" : "No", !Application.isMobilePlatform, 290f) != 0) SchermoIntero(!intero);
            Opzione(Posto(1, 0, sotto + titolo), (Opzioni.Voce.Nitidezza, "Immagine", null, s_nitidezze));
            if (Menu.Bottone(Posto(1, 1, sotto + titolo), "Rimetti com'era")) Opzioni.Rimetti();
            if (Hud.Adesso) Hud.Testo("Le scelte restano anche per la prossima volta", Posto(0, 1, sotto + titolo), 24f * u, Menu.Tenue, TextAnchor.MiddleLeft, Hud.Mano.Corsivo);
            Menu.ComandoScegli("Scegli e regola");
        }

        static void Opzione(Rect r, (Opzioni.Voce voce, string nome, string spiega, string[] valori) o)
        {
            int ora = Opzioni.Scelta(o.voce), poi = ora;
            if (o.valori == null) poi = Menu.Livello(r, o.nome, ora, Opzioni.Minimo(o.voce), Opzioni.Massimo(o.voce));
            else
            {
                int mossa = Menu.Regola(r, o.nome, o.valori[ora], true, 290f);
                if (mossa != 0) poi = (ora + mossa + o.valori.Length) % o.valori.Length;
            }
            if (poi == ora) return;
            Opzioni.Cambia(o.voce, poi);
            if (o.voce <= Opzioni.Voce.Ambiente) SalentoAudio.Assaggio(o.voce);
            else if (o.valori == null) SalentoAudio.PlayUi("hit");
        }

        /// <summary>Lo ricorda Unity da sola. In finestra: tre quarti dello schermo.</summary>
        static void SchermoIntero(bool si)
        {
            int w = Display.main.systemWidth, h = Display.main.systemHeight;
            if (si) Screen.SetResolution(w, h, FullScreenMode.FullScreenWindow);
            else Screen.SetResolution(w * 3 / 4, h * 3 / 4, FullScreenMode.Windowed);
        }
    }
}
