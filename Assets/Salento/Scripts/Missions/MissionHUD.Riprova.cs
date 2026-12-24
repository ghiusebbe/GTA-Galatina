using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Missione fallita: il gioco si ferma, dice com'è andata e chiede se riprovare. Chi lascia la missione apposta non la vede.
    /// Il ritorno all'inizio lo fa <see cref="MissionManager.Riprova"/>; il telaio è in <see cref="Menu"/>, come per la pausa.
    /// </summary>
    public partial class MissionHUD
    {
        // un attimo per vedere che cosa è successo; ricovero e arresto rimettono in piedi il giocatore dopo 4 e 3 secondi
        const float Attesa = 1.5f, AttesaMorte = 2.6f, AttesaArresto = 2.1f;

        MissionManager.Esito m_fallita;      // sullo schermo adesso
        float m_fallitaDa;
        string m_daDove, m_seLasci, m_durata, m_fatti, m_tentativo;

        /// <summary>C'è la domanda "Riprova", o si sta già tornando all'inizio: non si apre altro.</summary>
        public bool FermoAlFallimento => m_fallita != null || (MissionManager.Instance != null && MissionManager.Instance.Riprovo);

        // per ogni causa, nell'ordine di MissionManager.Causa: il colore della figura e un consiglio, che deve essere vero
        static readonly (Color32 colore, string consiglio)[] s_cause =
        {
            (new Color32(246, 69, 50, 255), "Mettiti al riparo: dopo dieci secondi senza colpi la vita risale da sola."),
            (new Color32(85, 138, 225, 255), "Con una stella basta un agente addosso per un attimo. In macchina non fermarti, e a piedi non farti raggiungere."),
            (new Color32(225, 138, 34, 255), "La linea viola sulla mappa è la strada più veloce."),
            (new Color32(92, 78, 72, 255), "Quando dal cofano esce il fumo il mezzo è messo male: piano, e attento alle botte."),
            (new Color32(140, 132, 124, 255), "Stai vicino a chi devi proteggere, e pensa prima a chi lo attacca."),
        };

        /// <param name="libero">Nessun pannello e nessuna pausa sullo schermo.</param>
        void GuardaFallita(MissionManager mm, bool libero)
        {
            var f = mm != null ? mm.Fallita : null;
            if (m_fallita != null)
            {
                if (f != m_fallita) ChiudiFallita();        // si riprova, e lo schermo è già nero; o è cominciata un'altra missione
                else if (SiSceglie(mm) && Comandi.Giu(KeyCode.Escape)) { mm.LasciaStare(); ChiudiFallita(); }
                return;
            }
            if (f == null || mm.Riprovo) return;
            float da = Time.time - f.quando;
            if (da > 30f) mm.LasciaStare();                 // teneva aperto altro: ormai è andata
            else if (libero && !m_apertura && !PlayerController.CutsceneActive && FollowCamera.ShowroomTarget == null && !OfficinaGarage.Buio && !SalaSlotInterno.Buio
                && da > (f.causa == MissionManager.Causa.Morte ? AttesaMorte : f.causa == MissionManager.Causa.Arresto ? AttesaArresto : Attesa)) ApriFallita(mm, f);
        }

        /// <summary>I primi istanti non contano: si stava ancora correndo o sparando con gli stessi tasti.</summary>
        bool SiSceglie(MissionManager mm) => !mm.Riprovo && Time.unscaledTime - m_fallitaDa > 0.5f;

        void ApriFallita(MissionManager mm, MissionManager.Esito f)
        {
            m_fallita = f;
            m_fallitaDa = Time.unscaledTime;
            Time.timeScale = 0f;
            AudioListener.pause = true;
            m_bigUntil = 0f;                                // il titolo "Missione fallita" adesso è qui
            Hud.Occupa(Hud.Posto.Pannello, new Rect(0f, 0f, Screen.width, Screen.height));
            SalentoAudio.PlayUi("hit");

            int minuti = Mathf.RoundToInt(f.ora * 60f), secondi = Mathf.RoundToInt(f.durata);
            m_daDove = "Da capo" + (f.colMezzo ? ", col tuo mezzo" : "") + ": " + SalentoMinimap.Dove(new Vector2(f.inizio.x, f.inizio.z), 25f, true)
                + (f.ora >= 0f ? $", ore {minuti / 60 % 24}:{minuti % 60:00}" : "");
            var ped = Ped.Instance;
            bool arresto = SalentoGame.InArresto, ricovero = !arresto && ped != null && ped.IsDead;
            int conto = Mathf.Clamp(mm.Save.money, 0, arresto ? SalentoGame.Multa : SalentoGame.HospitalCost);
            m_seLasci = arresto ? "Ti portano in caserma" + (conto > 0 ? ", multa di " + Hud.Euro(conto) : "")
                : ricovero ? "Ti portano all'ospedale" + (conto > 0 ? ", cure per " + Hud.Euro(conto) : "")
                : "Resta sulla mappa" + (string.IsNullOrEmpty(f.missione.giver) ? "" : ": te la dà " + f.missione.giver);
            m_durata = secondi < 60 ? secondi + " s" : $"{secondi / 60} min {secondi % 60} s";
            m_fatti = f.obiettivi > 0 ? $"{f.fatti} di {f.obiettivi}" : null;
            m_tentativo = Hud.Numero(f.tentativo);
        }

        void ChiudiFallita()
        {
            if (m_fallita == null) return;
            m_fallita = null;
            Time.timeScale = 1f;
            AudioListener.pause = false;
        }

        void Riprova(MissionManager mm)
        {
            var f = m_fallita;
            string sopra = string.IsNullOrEmpty(f.missione.dialectTitle) ? f.missione.title : f.missione.dialectTitle;
            var r = Menu.Apri("riprova", 0, "Missione fallita", sopra, 1260f, 800f, int.MinValue);
            float u = Hud.U, alta = Mathf.Min(100f * u, r.height * 0.21f);
            var voce = new Rect(r.x, r.y, Mathf.Min(540f * u, r.width * 0.48f), alta - 10f * u);
            bool riprova = Menu.Voce(voce, true, "Riprova", m_daDove, null, Hud.Panna);
            voce.y += alta;
            bool lascia = Menu.Voce(voce, true, "Lascia stare", m_seLasci, null, Hud.Panna);

            var (colore, consiglio) = s_cause[(int)f.causa];
            if (Hud.Adesso)
            {
                float y = r.y + 412f * u;
                if (!string.IsNullOrEmpty(f.obiettivo))
                    Nota("Eri arrivato qui", Comandi.Testo(f.obiettivo), new Rect(r.x + 4f * u, voce.yMax + 56f * u, voce.width - 4f * u, y - voce.yMax - 90f * u));
                Nota("Nu cunsiju", consiglio, Rect.MinMaxRect(r.x + 4f * u, y, r.xMax, r.yMax));
                ComEAndata(f, colore, new Rect(voce.xMax + 48f * u, r.y, r.xMax - voce.xMax - 48f * u, y - r.y));
            }

            Menu.ComandoScegli();
            Menu.ComandoConferma("Conferma");
            lascia |= Menu.Comando(KeyCode.Escape, "Lascia stare");
            Menu.Chiudi();
            if (!SiSceglie(mm)) return;
            if (riprova) mm.Riprova();
            else if (lascia) { mm.LasciaStare(); ChiudiFallita(); }
        }

        /// <summary>Un titoletto a penna, con la riga di scrittura in cima al riquadro, e il testo sotto.</summary>
        static void Nota(string titolo, string testo, Rect r)
        {
            float u = Hud.U;
            Hud.Riga(titolo, r.x, r.y, 31f * u, Hud.Rosso, 0f, Hud.Mano.Penna);
            Hud.Testo(testo, Rect.MinMaxRect(r.x, r.y + 13f * u, r.xMax, r.yMax), 27f * u, Hud.Panna, TextAnchor.UpperLeft, Hud.Mano.Forte, true);
        }

        /// <summary>A destra: il motivo, col suo disegno sulla pelle del tamburello, e i numeri del tentativo.</summary>
        void ComEAndata(MissionManager.Esito f, Color32 colore, Rect r)
        {
            float u = Hud.U, d = 216f * u, y = r.y + d + 12f * u;
            Tamburello(new Rect(r.x, r.y - 6f * u, d, d), (int)f.causa + 1, colore);
            float x = r.x + d + 26f * u, larga = r.xMax - x, cap = 38f * u, alto;
            while ((alto = Hud.ScrittaACapo(f.motivo, x, 0f, larga, cap, Hud.Tufo, false)) > 176f * u && cap > 22f * u) cap -= 3f * u;
            Hud.ScrittaACapo(f.motivo, x, r.y + (d - alto) * 0.5f - 6f * u, larga, cap, Hud.Tufo);

            float alta = 46f * u;
            void Dato(string nome, string valore)
            {
                if (valore == null) return;
                Menu.Dato(new Rect(r.x, y, r.width, alta), nome, valore, Hud.Tufo);
                y += alta;
            }
            Dato("Obiettivi raggiunti", m_fatti);
            Dato("Quanto è durata", m_durata);
            Dato("Tentativo", m_tentativo);
        }

        /// <summary>Il tamburello con una figura di Hud/motivi.png in mezzo. Appena compare trema, come se ci avessero dato un colpo.</summary>
        void Tamburello(Rect r, int figura, Color32 colore)
        {
            var foglio = Hud.Immagine("motivi");
            var anello = Hud.Immagine("tamburello");
            if (foglio == null || anello == null) return;
            float t = Time.unscaledTime - m_fallitaDa;
            var m0 = GUI.matrix;
            if (t < 1.2f) GUIUtility.RotateAroundPivot(11f * Mathf.Sin(t * 26f) * Mathf.Exp(-t * 4.5f), r.center);
            void Casella(int i, float quanto, Color c)
            {
                GUI.color = c;
                GUI.DrawTextureWithTexCoords(new Rect(r.center.x - r.width * quanto * 0.5f, r.center.y - r.height * quanto * 0.5f, r.width * quanto, r.height * quanto),
                    foglio, new Rect(i % 3 / 3f, i < 3 ? 0.5f : 0f, 1f / 3f, 0.5f));
            }
            Casella(0, 0.8f, Color.white);
            Casella(figura, 0.47f, colore);
            GUI.color = Color.white;
            GUI.DrawTexture(r, anello);
            GUI.matrix = m0;
        }

        /// <summary>A un tentativo dopo il primo, nella banda nera in alto: la scena già vista si salta con un tasto.</summary>
        void InvitoSalto(float W, float H)
        {
            if (!Hud.Adesso) return;
            float u = Hud.U, t = 30f * u, corpo = 27f * u, y = H * 0.055f;
            string tasto = Comandi.Nome(KeyCode.Return);
            const string testo = "Salta la scena";
            float x = W - 40f * u - Hud.LargaRiga(testo, corpo);
            Hud.Riga(testo, x, y + corpo * 0.36f, corpo, Hud.Panna);
            Hud.Tasto(tasto, x - 12f * u - Hud.LargaTasto(tasto, t), y, t);
        }
    }
}
