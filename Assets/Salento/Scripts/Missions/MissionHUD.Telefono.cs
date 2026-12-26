using System;
using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.Geo;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// Il telefono (T, croce sinistra), in basso a destra: schermata principale, rubrica, chiamate, suoneria. Il gioco non si ferma. Nelle
    /// telefonate delle missioni sale da solo per metà, con la faccia di chi chiama. Regole in Docs/Salento/TELEFONO.md; chi c'è e che cosa
    /// risponde in telefono.json (<see cref="Telefono"/>); che cosa succede dopo in SalentoActivities.Telefono.cs; le immagini le fa
    /// Tools/genera_telefono.py, e le misure in "punti" qui sotto sono le stesse.
    /// Col tocco (<see cref="Tocco"/>) lo schermo del telefono si tocca davvero: una voce si sceglie col dito, un elenco lungo si trascina,
    /// e le due scritte in fondo sono pulsanti (<see cref="DitoSulTelefono"/>).
    /// </summary>
    public partial class MissionHUD
    {
        public KeyCode phoneKey = KeyCode.T;

        enum Pagina { Casa, Rubrica, Chiamate, Suoneria, Taxi, Mimmo, Padrone, Linea }
        enum StatoLinea { Squilla, Chiama, InLinea, Finita, Muto }

        class RigaTel
        {
            public string nome, sotto, destra;
            public Texture2D volto;
            public int icona = -1;
            public bool caro;                       // non bastano i soldi
            public Telefono.Contatto contatto;
            public TownData citta;
            public AutoCercata auto;                // la lista di Don Mimmo, o l'auto di cui si chiama il padrone
            public string iniziale;                 // marca senza stemma: la sua lettera
        }

        const float Largo = 230f, Intero = 464f, Mezzo = 228f;      // il corpo con la sua aria; quanto sporge dal basso, tutto e a metà
        const float SchermoDa = 19f, SchermoLargo = 192f, SchermoAlto = 418f;
        const int IcFatta = 6, IcRicevuta = 5, IcCornetta = 0, IcMappa = 7, IcSpunta = 8;      // nell'ordine di ICONE in genera_telefono.py
        const int MaxChiamate = 12;
        static readonly Color s_inchiostro = new Color32(46, 27, 15, 255), s_tenue = new Color32(203, 187, 160, 255), s_anello = new Color32(190, 150, 96, 255);
        static readonly string[] s_app = { "Rubrica", "Chiamate", "Suoneria" }, s_suonerie = { "Suona", "Vibra", "Silenzioso" }, s_sfondi = { "Festa", "Mare", "Ulivi" };

        bool m_tel, m_telCoda;              // in mano; appena messo via, col pulsante che l'ha chiuso ancora giù
        bool m_telMissione;                 // è salito da solo: chiama qualcuno della missione
        // Durante quella telefonata il telefono sale a metà, in basso a destra. Coi comandi a tocco no: lì ci sono i pulsanti del
        // pollice, e il pulsante dello sparo finirebbe sulla faccia di chi chiama. Resta il sottotitolo col nome.
        bool AMeta => m_telMissione && !Tocco.Mostra;
        bool m_orecchio;                    // sta telefonando da fermo, col telefono all'orecchio
        float m_telSu, m_telDa, m_telVita, m_telRipeti;
        int m_telArma, m_telScelta, m_telPrima;
        GameObject m_telMezzo;
        Vector2Int m_telVerso;
        Pagina m_pagina, m_paginaPrima;
        int m_sceltaPrima;
        readonly List<RigaTel> m_righeTel = new List<RigaTel>();
        string m_telOra, m_telLuogo;
        int m_telMinuto = -1;

        StatoLinea m_linea;
        string m_lineaChi, m_lineaTesto, m_nota, m_notaSotto, m_premioLista, m_chiPadrone;
        float m_lineaDa;
        int m_lineaSecondi = -1;
        bool m_telAvanti;
        Coroutine m_chiamata;

        // col tocco: i pezzi dello schermo che si toccano, segnati mentre li si disegna, e il dito che c'è sopra
        const KeyCode DitoTel = KeyCode.F15;        // un tasto che nessuno legge: Tocco lo tiene giù finché resta giù un dito posato sul telefono
        const int ToccoSi = -1, ToccoNo = -2, ToccoNiente = -3;
        struct PezzoTel { public Rect r; public int cosa; }     // cosa: il numero della voce, o ToccoSi / ToccoNo per le due scritte in fondo
        readonly List<PezzoTel> m_pezziTel = new List<PezzoTel>(16);
        Rect m_telCorpo;                    // tutto il telefono, dov'era nell'ultimo disegno
        float m_telRigaAlta;                // l'elenco disegnato: quanto è alta una riga in pixel (0 = in questa pagina non c'è) e quante ce ne stanno
        int m_telStanno;
        bool m_ditoGiu, m_ditoMosso;
        int m_ditoSu;
        Pagina m_ditoPagina;
        Vector2 m_ditoStrada;
        float m_ditoScorri;

        // ------------------------------------------------------------------ aprire e mettere via

        /// <param name="libero">Nessun pannello e nessuna pausa sullo schermo.</param>
        void GuardaTelefono(Ped ped, bool libero)
        {
            bool era = m_tel;
            bool si = libero && m_giro == Giro.Niente && PausaPossibile(ped) && !PlayerController.CutsceneActive && FollowCamera.ShowroomTarget == null
                && !ped.IsInPlane && !ped.IsSwimming && !ped.ATerra && !SalaSlotInterno.Dentro;
            if (!m_tel)
            {
                if (si && !m_telMissione && !IsShowingDialogue && Comandi.Giu(phoneKey)) ApriTelefono(ped);
            }
            // si mette via da solo: una botta, l'arma, un mezzo, il grilletto, la ruota, un pannello
            else if (!si || ped.UltimaBotta > m_telDa || ped.Health < m_telVita - 0.5f || ped.Weapon != m_telArma || SuChe(ped) != m_telMezzo
                || (!ped.IsInCraft && (Comandi.Gas > 0.45f || Comandi.Freno > 0.45f))) ChiudiTelefono();
            else UsaTelefono();
            if (m_tel) { m_telVita = ped.Health; LeggiOra(ped); }

            // col tocco il "tasto sinistro" è giù finché c'è un dito qualsiasi sullo schermo, anche quello della leva: lì non si conta
            bool premuti = (!Tocco.Attivo && (Input.GetMouseButton(0) || Input.GetMouseButton(1))) || Comandi.PulsanteA || Comandi.Tasto(KeyCode.Backspace);
            m_telCoda = m_tel || era || (m_telCoda && premuti);
            PlayerController.TelefonoAperto = m_telCoda;

            // sale e scende
            float meta = m_tel ? Intero : AMeta && ped != null && !ped.IsDead && !ped.IsInPlane && !PlayerController.CutsceneActive ? Mezzo : 0f;
            m_telSu = Mathf.Lerp(m_telSu, meta, 1f - Mathf.Exp(-16f * Time.unscaledDeltaTime));
            if (Mathf.Abs(m_telSu - meta) < 1f) m_telSu = meta;
        }

        static GameObject SuChe(Ped p) => p.CurrentVehicle != null ? p.CurrentVehicle.gameObject : p.CurrentBoat != null ? p.CurrentBoat.gameObject : null;

        void ApriTelefono(Ped ped)
        {
            m_tel = true;
            m_telDa = Time.time;
            m_telVita = ped.Health;
            m_telArma = ped.Weapon;
            m_telMezzo = SuChe(ped);
            m_telMinuto = -1;
            m_telVerso = Verso();           // la croce che l'ha aperto è ancora giù: non è un passo
            m_telRipeti = Time.unscaledTime + 0.4f;
            m_nota = m_notaSotto = null;
            m_ditoGiu = false;
            if (!ped.IsInCraft) { ped.ColTelefono = true; ped.IsCrouching = false; }
            Vai(Pagina.Casa, 0);
            SalentoAudio.PlayUi("hit");
        }

        void ChiudiTelefono()
        {
            if (!m_tel) return;
            m_tel = false;
            if (m_chiamata != null)         // riagganciato a metà: chi parlava si zittisce, e non succede niente
            {
                StopCoroutine(m_chiamata);
                m_chiamata = null;
                m_lineUntil = Mathf.Min(m_lineUntil, Time.time + 0.1f);
            }
            var ped = Ped.Instance;
            if (ped != null)
            {
                ped.ColTelefono = false;
                if (m_orecchio && !ped.IsDead && !ped.IsInCraft && !ped.ATerra) ped.Gesto("A piedi");
            }
            m_orecchio = false;
        }

        /// <summary>L'ora e il posto, scritti una volta al minuto di gioco.</summary>
        void LeggiOra(Ped ped)
        {
            var cielo = SalentoAtmosphere.Instance;
            var world = SalentoWorld.Instance;
            if (cielo == null || cielo.CurrentMinute == m_telMinuto) return;
            m_telMinuto = cielo.CurrentMinute;
            m_telOra = cielo.TimeFormatted;
            string tempo = cielo.CurrentWeather == SalentoAtmosphere.Weather.TemporaleEstivo ? "temporale" : cielo.CurrentWeather.ToString().ToLowerInvariant();
            Vector3 p = ped.transform.position;
            var town = world.GetNearestTown(p, out _);
            m_telLuogo = (town == null || world.FuoriPaese(town, p) > 40f ? "Campagna" : town.name) + ", " + tempo;
        }

        // ------------------------------------------------------------------ comandi

        static Vector2Int Verso() => new Vector2Int((Comandi.Tenuto(KeyCode.RightArrow) ? 1 : 0) - (Comandi.Tenuto(KeyCode.LeftArrow) ? 1 : 0),
            (Comandi.Tenuto(KeyCode.DownArrow) ? 1 : 0) - (Comandi.Tenuto(KeyCode.UpArrow) ? 1 : 0));

        /// <summary>Un passo quando si preme; tenendo premuto riparte dopo un attimo e poi corre.</summary>
        Vector2Int PassoTel()
        {
            var v = Verso();
            if (v != m_telVerso) { m_telVerso = v; m_telRipeti = Time.unscaledTime + 0.4f; return v; }
            if (v == Vector2Int.zero || Time.unscaledTime < m_telRipeti) return Vector2Int.zero;
            m_telRipeti = Time.unscaledTime + 0.11f;
            return v;
        }

        void UsaTelefono()
        {
            // col tocco ogni dito passa per un clic sinistro, ovunque si posi (anche sulla leva): lì vale solo quello che si tocca sul telefono
            bool tocco = Tocco.Attivo;
            bool clic = !tocco && Cursor.lockState == CursorLockMode.Locked && !FollowCamera.SwallowClick;
            var passo = PassoTel();
            float rotella = Input.mouseScrollDelta.y;
            if (Comandi.Giu(phoneKey) || Input.GetKeyDown(KeyCode.Escape)) { ChiudiTelefono(); return; }
            int dito = tocco ? DitoSulTelefono() : ToccoNiente;
            bool indietro = Comandi.Giu(KeyCode.Backspace) || (clic && Input.GetMouseButtonDown(1)) || dito == ToccoNo;
            bool scegli = Comandi.Giu(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter) || (clic && Input.GetMouseButtonDown(0)) || dito == ToccoSi;
            if (m_pagina == Pagina.Linea)
            {
                if (indietro || (scegli && m_linea == StatoLinea.Finita)) ChiudiTelefono();
                else if (scegli) m_telAvanti = true;
                return;
            }
            if (indietro) { Indietro(); return; }

            int n = m_pagina == Pagina.Casa ? s_app.Length + m_righeTel.Count : m_pagina == Pagina.Suoneria ? s_suonerie.Length + s_sfondi.Length : m_righeTel.Count;
            int s = m_telScelta;
            if (Mathf.Abs(rotella) > 0.1f) s += rotella > 0f ? -1 : 1;
            else if (m_pagina == Pagina.Casa) s = PassoCasa(s, passo);
            else s += passo.y;
            s = Mathf.Clamp(s, 0, Mathf.Max(0, n - 1));
            if (s != m_telScelta) { m_telScelta = s; SalentoAudio.PlayUi("hit"); }
            if (scegli && n > 0) Scegli(s);
        }

        /// <summary>
        /// Col tocco: il dito posato sul telefono. Su una voce la illumina subito e la sceglie quando si alza, se non si è mosso
        /// (se no, trascinando un elenco, partirebbe la chiamata della riga da cui si è cominciato); trascinato in su o in giù
        /// fa scorrere l'elenco, una riga alla volta. Dice che cosa fare: ToccoSi (scegli), ToccoNo (indietro) o ToccoNiente.
        /// </summary>
        int DitoSulTelefono()
        {
            if (Tocco.Giu(DitoTel))
            {
                // appena posato: su che cosa
                m_ditoGiu = true;
                m_ditoMosso = false;
                m_ditoStrada = Vector2.zero;
                m_ditoScorri = 0f;
                m_ditoPagina = m_pagina;
                m_ditoSu = ToccoNiente;
                for (int i = 0; i < m_pezziTel.Count; i++)
                    if (Tocco.Toccato(m_pezziTel[i].r)) { m_ditoSu = m_pezziTel[i].cosa; break; }
                if (m_ditoSu >= 0 && m_ditoSu != m_telScelta) { m_telScelta = m_ditoSu; SalentoAudio.PlayUi("hit"); }
                return ToccoNiente;
            }
            if (!m_ditoGiu) return ToccoNiente;
            if (Tocco.Tenuto(DitoTel))
            {
                float aria = 2f * Tocco.Mm;         // la stessa che Tocco.Zona prende attorno al telefono
                Vector2 d = Tocco.Trascinato(new Rect(m_telCorpo.x - aria, m_telCorpo.y - aria, m_telCorpo.width + 2f * aria, m_telCorpo.height + 2f * aria));
                m_ditoStrada += d;
                if (m_ditoStrada.sqrMagnitude > 4f * Tocco.Mm * Tocco.Mm) m_ditoMosso = true;      // più di due millimetri: non è un tocco
                int n = m_righeTel.Count;
                if (m_ditoPagina != m_pagina || m_telRigaAlta < 1f || n <= m_telStanno) return ToccoNiente;
                m_ditoScorri -= d.y;                // il dito va in su, l'elenco va avanti
                int righe = (int)(m_ditoScorri / m_telRigaAlta);
                if (righe == 0) return ToccoNiente;
                m_ditoMosso = true;
                m_ditoScorri -= righe * m_telRigaAlta;
                int prima = Mathf.Clamp(m_telPrima + righe, 0, n - m_telStanno);
                if (prima == m_telPrima) { m_ditoScorri = 0f; return ToccoNiente; }      // in cima o in fondo
                m_telPrima = prima;
                m_telScelta = Mathf.Clamp(m_telScelta, prima, prima + m_telStanno - 1);     // la riga scelta resta fra quelle che si vedono
                SalentoAudio.PlayUi("hit");
                return ToccoNiente;
            }
            // si è alzato
            m_ditoGiu = false;
            if (m_ditoMosso || m_ditoPagina != m_pagina || m_ditoSu == ToccoNiente) return ToccoNiente;
            if (m_ditoSu == ToccoNo) return ToccoNo;
            if (m_ditoSu >= 0) m_telScelta = m_ditoSu;
            return ToccoSi;
        }

        /// <summary>Col tocco: questo pezzo dello schermo del telefono (in punti) si tocca. cosa: il numero della voce, ToccoSi o ToccoNo.</summary>
        void Toccabile(float x, float y, float w, float h, int cosa)
        {
            if (Tocco.Attivo && m_tel) m_pezziTel.Add(new PezzoTel { r = Tel(x, y, w, h), cosa = cosa });
        }

        /// <summary>Nella schermata principale: tre icone, e sotto le facce di chi si può chiamare.</summary>
        int PassoCasa(int s, Vector2Int passo)
        {
            int app = s_app.Length, facce = m_righeTel.Count;
            if (passo.y > 0 && s < app && facce > 0) return app + Mathf.RoundToInt(s * (facce - 1) / (app - 1f));
            if (passo.y < 0 && s >= app) return facce < 2 ? 1 : Mathf.RoundToInt((s - app) * (app - 1f) / (facce - 1));
            return s < app ? Mathf.Clamp(s + passo.x, 0, app - 1) : Mathf.Clamp(s + passo.x, app, app + facce - 1);
        }

        void Scegli(int s)
        {
            var save = MissionManager.Instance.Save;
            switch (m_pagina)
            {
                case Pagina.Casa:
                    if (s < s_app.Length) Vai(Pagina.Rubrica + s, 0);
                    else Contatta(m_righeTel[s - s_app.Length]);
                    break;
                case Pagina.Rubrica:
                case Pagina.Chiamate:
                    Contatta(m_righeTel[s]);
                    break;
                case Pagina.Suoneria:
                    if (s < s_suonerie.Length) { save.suoneria = s; Suona(save); }
                    else if (Telefono.SonoGino) save.sfondoGino = s - s_suonerie.Length;
                    else save.sfondo = s - s_suonerie.Length;
                    save.Store();
                    break;
                case Pagina.Taxi:
                    Chiama(m_righeTel[s].contatto.nome, m_righeTel[s].contatto, m_righeTel[s].citta);
                    break;
                case Pagina.Mimmo:
                    var a = m_righeTel[s].auto;
                    if (a == null) { Chiama(m_righeTel[s].contatto.nome, m_righeTel[s].contatto, null); break; }
                    if (a.fatta || SalentoMinimap.Instance == null) break;
                    SalentoMinimap.Instance.Segna(AutoSuCommissione.Instance.Dove(a));
                    AutoSuCommissione.Instance.Avvisa("Segnata sulla mappa: " + m_righeTel[s].sotto, 4f);
                    SalentoAudio.PlayUi("ui_ok");
                    ChiudiTelefono();
                    break;
                case Pagina.Padrone:
                    var ritorno = CavalloDiRitorno.Instance;
                    if (ritorno.Voce == null) { Indietro(); break; }     // nel frattempo l'auto non è più qui
                    if (s == 1) { ritorno.Nascondi(); ChiudiTelefono(); break; }
                    if (WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0) { AutoSuCommissione.Instance.Avvisa("Prima semina i carabinieri", 4f); break; }
                    var lui = ritorno.Contatto();
                    if (lui != null) Chiama(lui.nome, lui, null);
                    else AutoSuCommissione.Instance.Avvisa("Qui vicino non c'è un posto fuori mano", 4f);
                    break;
            }
        }

        /// <summary>In cima alla rubrica: il padrone dell'auto rubata, l'appuntamento già preso con lui o l'auto lasciata in campagna.</summary>
        RigaTel RigaPadrone()
        {
            var ritorno = CavalloDiRitorno.Instance;
            if (ritorno == null || MissionManager.Instance.ActiveMission != null) return null;
            var n = CavalloDiRitorno.Nascosta;
            var a = ritorno.Voce;
            if (a != null)
                return ConStemma(new RigaTel { nome = Padroni.Di(a.padrone).Nome, sotto = ritorno.Fissato ? ritorno.Dove : VehicleCatalog.GetName(a.model),
                    destra = Hud.Euro(ritorno.Prezzo(false)), icona = ritorno.Fissato ? IcMappa : IcCornetta, auto = a });
            if (n == null || !AutoSuCommissione.Aperta) return null;
            a = MissionManager.Instance.Save.listaAuto.Find(x => x.model == n.model && !x.fatta);
            if (a == null) return null;
            int ore = Mathf.CeilToInt(n.ore);
            return ConStemma(new RigaTel { nome = "Auto nascosta", sotto = VehicleCatalog.GetName(a.model),
                destra = a.pulita ? "non la cercano" : ore > 0 ? $"ancora {(ore == 1 ? "un'ora" : ore + " ore")}" : "stai alla larga", icona = IcMappa, auto = a });
        }

        static RigaTel ConStemma(RigaTel r)
        {
            string marca = VehicleCatalog.GetEntry(r.auto.model)?.marca ?? "";
            r.volto = Stemmi.Marca(marca);
            r.iniziale = marca.Length > 0 ? marca.Substring(0, 1) : "";
            return r;
        }

        /// <summary>Con l'appuntamento preso o l'auto nascosta, la riga del padrone segna il posto sulla mappa.</summary>
        void SegnaPadrone()
        {
            var n = CavalloDiRitorno.Nascosta;
            bool lui = CavalloDiRitorno.Instance.Voce != null;
            if (SalentoMinimap.Instance == null || (!lui && n == null)) return;
            SalentoMinimap.Instance.Segna(lui ? CavalloDiRitorno.Instance.Posto : new Vector3(n.x, n.y, n.z));
            AutoSuCommissione.Instance.Avvisa("Segnata sulla mappa: " + (lui ? CavalloDiRitorno.Instance.Dove : "l'auto nascosta"), 4f);
            SalentoAudio.PlayUi("ui_ok");
            ChiudiTelefono();
        }

        /// <summary>Pagine che si aprono da un contatto: tornando indietro si torna da dove si veniva.</summary>
        static bool DiUno(Pagina p) => p == Pagina.Taxi || p == Pagina.Mimmo || p == Pagina.Padrone;

        /// <summary>Il taxi vuole sapere prima dove, Don Mimmo ha anche la lista delle auto; gli altri si chiamano e basta.</summary>
        void Contatta(RigaTel r)
        {
            if (r.auto != null)
            {
                if (r.icona == IcMappa) SegnaPadrone();
                else if (CavalloDiRitorno.Instance.Voce != null) Vai(Pagina.Padrone, 0);
                return;
            }
            if (r.contatto != null && r.contatto.fa == "taxi") { Vai(Pagina.Taxi, 0, r.contatto); return; }
            if (HaLaLista(r.contatto)) { Vai(Pagina.Mimmo, 0, r.contatto); return; }
            Chiama(r.contatto != null ? r.contatto.nome : r.nome, r.contatto, null);
        }

        void Indietro()
        {
            if (m_pagina == Pagina.Casa) ChiudiTelefono();
            else if (DiUno(m_pagina) || m_pagina == Pagina.Linea) Vai(m_paginaPrima, m_sceltaPrima);
            else Vai(Pagina.Casa, m_pagina - Pagina.Rubrica);
        }

        static bool HaLaLista(Telefono.Contatto c) => c != null && !string.IsNullOrEmpty(c.lista) && AutoSuCommissione.Aperta;

        void Vai(Pagina dove, int scelta, Telefono.Contatto uno = null)
        {
            var mm = MissionManager.Instance;
            if ((DiUno(dove) || dove == Pagina.Linea) && !DiUno(m_pagina)) { m_paginaPrima = m_pagina; m_sceltaPrima = m_telScelta; }
            m_pagina = dove;
            m_telPrima = 0;
            m_righeTel.Clear();
            var padrone = dove == Pagina.Rubrica ? RigaPadrone() : null;
            if (padrone != null) m_righeTel.Add(padrone);
            if (dove == Pagina.Casa || dove == Pagina.Rubrica)
                foreach (var c in Telefono.Contatti)
                {
                    if (!Telefono.InRubrica(c, mm.Save, Telefono.SonoGino)) continue;
                    m_righeTel.Add(new RigaTel { nome = dove == Pagina.Casa ? c.breve : c.nome, sotto = HaLaLista(c) ? c.cheLista : c.che, destra = Telefono.Prezzo(c, mm.Save), volto = Telefono.Volto(c.nome), contatto = c });
                }
            else if (dove == Pagina.Chiamate)
                foreach (string riga in mm.Save.chiamate)
                {
                    var p = riga.Split('|');            // chi|f (fatta) o r (ricevuta)|ora
                    if (p.Length < 3) continue;
                    Telefono.Contatto c = null;
                    foreach (var x in Telefono.Contatti) if (x.nome == p[0] && Telefono.InRubrica(x, mm.Save, Telefono.SonoGino)) c = x;
                    m_righeTel.Add(new RigaTel { nome = Telefono.Nome(p[0]), sotto = (p[1] == "f" ? "Fatta, " : "Ricevuta, ") + p[2], icona = p[1] == "f" ? IcFatta : IcRicevuta, volto = Telefono.Volto(p[0]), contatto = c });
                }
            else if (dove == Pagina.Taxi)
            {
                var qui = SalentoWorld.Instance.GetNearestTown(Ped.Instance.transform.position, out _);
                var paesi = new List<(float km, TownData t)>();
                foreach (var t in SalentoWorld.Instance.Data.towns) if (t != qui) paesi.Add((SalentoActivities.KmPerAndare(t), t));
                paesi.Sort((a, b) => a.km.CompareTo(b.km));
                foreach (var (km, t) in paesi)
                {
                    int costo = CostoTaxi(uno, t);
                    m_righeTel.Add(new RigaTel { nome = t.name, sotto = Mathf.Max(1, Mathf.RoundToInt(km)) + " km", destra = Hud.Euro(costo), caro = costo > mm.Save.money, contatto = uno, citta = t });
                }
            }
            else if (dove == Pagina.Mimmo)
            {
                m_righeTel.Add(new RigaTel { nome = "Ripara l'auto", sotto = "Quella che hai adesso", destra = Telefono.Prezzo(uno, mm.Save), volto = Telefono.Volto(uno.nome), contatto = uno });
                foreach (var a in mm.Save.listaAuto)
                {
                    string paese = SalentoWorld.Instance.Data.towns.Find(t => t.id == a.paese)?.name;
                    m_righeTel.Add(ConStemma(new RigaTel { nome = VehicleCatalog.GetName(a.model), sotto = a.resa ? Padroni.Ridata(a) : a.fatta ? "Consegnata" : CavalloDiRitorno.Nasconde(a) ? "Nascosta" : a.gira ? paese + ", in giro" : paese + ", " + a.via,
                        destra = a.fatta ? "" : Hud.Euro(ListaAuto.Paga(a.model, 1f)), auto = a, icona = a.fatta ? IcSpunta : IcMappa }));
                }
                m_premioLista = mm.Save.listaAuto.Exists(a => a.resa) ? "Una è tornata al padrone: niente premio" : "Tutte e tre: altri " + Hud.Euro(ListaAuto.Premio(mm.Save.listeAuto));
            }
            else if (dove == Pagina.Padrone)
            {
                var ritorno = CavalloDiRitorno.Instance;
                var a = ritorno.Voce;
                m_chiPadrone = Padroni.Di(a.padrone).Nome;
                m_righeTel.Add(new RigaTel { nome = "Chiama", sotto = "La rivuole indietro", destra = Hud.Euro(ritorno.Prezzo(false)), volto = Telefono.Volto("") });
                if (!a.pulita)
                    m_righeTel.Add(ConStemma(new RigaTel { nome = "Nascondi l'auto", sotto = $"{Mathf.RoundToInt(Padroni.Quarantena)} ore in campagna", destra = "poi " + Hud.Euro(ritorno.Prezzo(true)), auto = a, icona = IcMappa }));
                m_premioLista = a.pulita ? "Non la cerca nessuno" : "Se ha il localizzatore, chi la cerca la trova";
            }
            m_telScelta = Mathf.Max(0, scelta);
        }

        static int CostoTaxi(Telefono.Contatto c, TownData a) => c.costo + Mathf.RoundToInt(SalentoActivities.KmPerAndare(a) * c.alKm);

        // ------------------------------------------------------------------ chiamare

        void MostraLinea(string chi, StatoLinea stato)
        {
            m_pagina = Pagina.Linea;
            m_lineaChi = chi;
            m_linea = stato;
            m_lineaDa = Time.time;
            m_lineaSecondi = -1;
            m_nota = m_notaSotto = null;
        }

        void Chiama(string chi, Telefono.Contatto c, TownData dove)
        {
            if (!DiUno(m_pagina)) { m_paginaPrima = m_pagina; m_sceltaPrima = m_telScelta; }
            MostraLinea(chi, StatoLinea.Chiama);
            m_chiamata = StartCoroutine(Telefonata(chi, c, dove));
        }

        IEnumerator Telefonata(string chi, Telefono.Contatto c, TownData dove)
        {
            SegnaChiamata(chi, true);
            var ped = Ped.Instance;
            if (!ped.IsInCraft && ped.Movement.sqrMagnitude < 0.01f) { ped.Gesto("Telefono"); m_orecchio = true; }
            SalentoAudio.PlayUi("linea");
            yield return new WaitForSeconds(1.6f);
            Action dopo = null;
            string cerca = null, quando = c == null ? null : Risposta(c, dove, out dopo, out cerca);
            if (quando == null)
            {
                m_linea = StatoLinea.Muto;
                SalentoAudio.PlayUi("linea");
                yield return new WaitForSeconds(1.8f);
                m_chiamata = null;
                ChiudiTelefono();
                yield break;
            }
            m_linea = StatoLinea.InLinea;
            m_lineaDa = Time.time;
            foreach (var l in Telefono.Risponde(c, quando, cerca, dove != null ? dove.name : null))
            {
                m_telAvanti = false;
                Battuta(l);
                for (float fino = Time.time + l.Durata; Time.time < fino && !m_telAvanti;) yield return null;
            }
            m_lineUntil = Mathf.Min(m_lineUntil, Time.time + 0.2f);
            m_linea = StatoLinea.Finita;
            dopo?.Invoke();
            yield return new WaitForSeconds(m_nota != null ? 2.6f : 1f);
            m_chiamata = null;
            ChiudiTelefono();
        }

        /// <summary>Quale risposta di telefono.json va bene adesso, e che cosa succede quando ha finito di parlare. Null = non risponde.</summary>
        string Risposta(Telefono.Contatto c, TownData citta, out Action dopo, out string cerca)
        {
            dopo = null;
            cerca = null;
            var mm = MissionManager.Instance;
            var acts = SalentoActivities.Instance;
            var ped = Ped.Instance;
            // sta facendo la missione con te: se è qui te lo dice a voce, se no ha altro da fare
            if (mm.NelCast(c.nome, out var lui))
                return lui != null && (lui.transform.position - ped.transform.position).sqrMagnitude < 40f * 40f ? "qui" : null;
            if (WantedSystem.Instance != null && WantedSystem.Instance.Stars > 0) return "stelle";
            bool missione = mm.ActiveMission != null, gratis = Telefono.Gratis(c, mm.Save);
            int costo = gratis ? 0 : citta != null ? CostoTaxi(c, citta) : c.costo;
            bool Paga() => costo == 0 || mm.Save.TrySpend(costo);
            switch (c.fa)
            {
                case "consiglio":
                {
                    if (missione) return "missione";
                    MissionData m = null;
                    foreach (var x in mm.Missions) if (!x.IsSide && !mm.Save.IsCompleted(x.id) && mm.IsAvailable(x)) { m = x; break; }
                    if (m == null) m = PiuVicina(mm, 0f);
                    if (m == null || !Lontano(mm, m, out float metri, out var p)) return "niente";
                    cerca = m.giver;
                    dopo = () =>
                    {
                        if (SalentoMinimap.Instance != null) SalentoMinimap.Instance.Segna(p);
                        m_nota = metri < Vicino ? "È qui vicino" : Dove(m, p);
                        m_notaSotto = "Segnato sulla mappa";
                    };
                    return m.giver == c.nome ? "casa" : "normale";
                }
                case "auto":
                    if (ped.IsInCraft) return "auto";
                    if (mm.Save.money < costo) return "senza_soldi";
                    dopo = () => { if (acts != null && Paga()) { acts.PortaLaPandora(); m_nota = "Sta arrivando"; m_notaSotto = "La trovi sulla mappa"; } };
                    return gratis ? "gratis" : "normale";
                case "taxi":
                    if (ped.IsInCraft) return "auto";
                    if (missione) return "missione";
                    if (mm.Save.tassistaOffeso)         // il collega l'ha raccontato: una volta sola, poi tornano a prendere i soldi
                    {
                        dopo = () => { mm.Save.tassistaOffeso = false; mm.Save.Store(); };
                        return "abusivo";
                    }
                    if (mm.Save.money < costo) return "senza_soldi";
                    dopo = () => { if (acts != null && Paga()) acts.PrendiIlTaxi(citta); };
                    return "normale";
                case "ripara":
                {
                    if (missione) return "missione";
                    var auto = SalentoActivities.DaRiparare();
                    if (auto == null) return "niente_auto";
                    if (!SalentoActivities.Rotta(auto)) return "sana";
                    if (mm.Save.money < costo) return "senza_soldi";
                    dopo = () => { if (acts != null && auto != null && Paga()) acts.RiparaQui(auto); };
                    return "normale";
                }
                case "padrone":
                    dopo = () => { if (CavalloDiRitorno.Instance.Fissa()) { m_nota = "Ti aspetta"; m_notaSotto = CavalloDiRitorno.Instance.Dove; } };
                    return "normale";
                default: return null;
            }
        }

        // ------------------------------------------------------------------ le telefonate delle missioni

        static void Suona(SalentoSave save)
        {
            if (save.suoneria < 2) SalentoAudio.PlayUi(save.suoneria == 0 ? "squillo" : "vibra");
        }

        /// <summary>Squilla da una missione: il telefono sale per metà, con la faccia di chi è.</summary>
        void OnSquillo(string chi)
        {
            Suona(MissionManager.Instance.Save);
            chi = Telefono.Chi(chi);
            SegnaChiamata(chi, false);
            ChiudiTelefono();
            if (PlayerController.CutsceneActive) return;
            MostraLinea(chi, StatoLinea.Squilla);
            m_telMissione = true;
        }

        /// <summary>Una battuta della missione: se viene dal telefono si vede chi è, se parla uno che è lì il telefono va via.</summary>
        void GuardaChiParla(DialogueLine l)
        {
            ChiudiTelefono();
            if (l.speaker != null && l.speaker.Contains("(al telefono)"))
            {
                string chi = Telefono.Chi(l.speaker);
                if (!m_telMissione || m_lineaChi != chi || m_linea != StatoLinea.InLinea) MostraLinea(chi, StatoLinea.InLinea);
                m_telMissione = !PlayerController.CutsceneActive;
            }
            else if (l.speaker != Looks.PlayerName) m_telMissione = false;
        }

        static void SegnaChiamata(string chi, bool fatta)
        {
            var save = MissionManager.Instance.Save;
            string uguale = chi + (fatta ? "|f|" : "|r|");
            if (save.chiamate.Count > 0 && save.chiamate[0].StartsWith(uguale, StringComparison.Ordinal)) save.chiamate.RemoveAt(0);     // la stessa due volte di fila: una riga
            save.chiamate.Insert(0, uguale + (SalentoAtmosphere.Instance != null ? SalentoAtmosphere.Instance.TimeFormatted : ""));
            if (save.chiamate.Count > MaxChiamate) save.chiamate.RemoveRange(MaxChiamate, save.chiamate.Count - MaxChiamate);
            save.Store();
        }

        // ------------------------------------------------------------------ disegno: tutto in punti, dall'angolo in alto a sinistra dello schermo

        float m_telX, m_telY, m_telK;

        Rect Tel(float x, float y, float w, float h) => new Rect(m_telX + x * m_telK, m_telY + y * m_telK, w * m_telK, h * m_telK);

        void DisegnaTelefono(float W, float H, float u)
        {
            if (!Hud.Adesso) return;
            m_pezziTel.Clear();
            m_telRigaAlta = 0f;
            m_telK = 1.5f * u;
            // il posto lo prende subito tutto, anche mentre sale: quello che c'era si sposta una volta sola
            float posto = Mathf.Max(m_telSu, m_tel ? Intero : AMeta ? Mezzo : 0f) * m_telK;
            if (!Hud.Occupa(Hud.Posto.Telefono, new Rect(W - 378f * u, H - posto, Largo * m_telK, posto))) return;
            float scossa = m_pagina == Pagina.Linea && m_linea == StatoLinea.Squilla ? Mathf.Sin(Time.unscaledTime * 70f) * 1.2f : 0f;
            m_telX = W - 378f * u + (SchermoDa + scossa) * m_telK;
            m_telY = H + (SchermoDa - m_telSu) * m_telK;
            m_telCorpo = new Rect(m_telX - SchermoDa * m_telK, m_telY - SchermoDa * m_telK, Largo * m_telK, (Intero - 8f) * m_telK);
            // col tocco, in mano: un dito posato sul telefono è del telefono, non della leva né della visuale
            if (m_tel) Tocco.Zona(m_telCorpo, DitoTel);

            bool gino = Telefono.SonoGino;
            var save = MissionManager.Instance.Save;
            int sfondo = Mathf.Clamp(gino ? save.sfondoGino : save.sfondo, 0, s_sfondi.Length - 1);
            var carta = Hud.Immagine(m_pagina == Pagina.Casa ? s_carte[sfondo] : s_carteScure[sfondo]);
            if (carta != null) GUI.DrawTexture(Tel(-1.5f, -1.5f, SchermoLargo + 3f, SchermoAlto + 3f), carta);      // un filo sotto la cornice: se no dal bordo si vede il gioco
            switch (m_pagina)
            {
                case Pagina.Casa: DisegnaCasa(save); break;
                case Pagina.Rubrica: Intesta("Rubrica"); DisegnaRighe(60f, 42f); Tasti(m_righeTel.Count > 0 && m_righeTel[m_telScelta].auto != null ? m_righeTel[m_telScelta].icona == IcMappa ? "Segna" : "Apri" : "Chiama", "Indietro"); break;
                case Pagina.Chiamate:
                    Intesta("Chiamate");
                    if (m_righeTel.Count == 0) Dici("Ancora nessuna", SchermoLargo * 0.5f, 200f, 15f, s_tenue, 0.5f, Hud.Mano.Piana);
                    DisegnaRighe(52f, 34f);
                    Tasti(m_righeTel.Count > 0 ? "Richiama" : null, "Indietro");
                    break;
                case Pagina.Taxi: Intesta("Dove vai?"); DisegnaRighe(Tocco.Mostra ? 52f : 40f, 0f); Tasti("Chiama", "Indietro"); break;     // col dito, righe più alte: sei invece di sette
                case Pagina.Mimmo:
                    Intesta("Don Mimmo");
                    DisegnaRighe(60f, 42f);
                    Dici(m_premioLista, SchermoLargo * 0.5f, 324f, 13.5f, Hud.Tufo, 0.5f, Hud.Mano.Piana, SchermoLargo - 24f);
                    var scelta = m_righeTel[m_telScelta].auto;
                    Tasti(scelta == null ? "Chiama" : scelta.fatta ? null : "Segna", "Indietro");
                    break;
                case Pagina.Padrone:
                    Intesta(m_chiPadrone);
                    DisegnaRighe(60f, 42f);
                    Dici(m_premioLista, SchermoLargo * 0.5f, 324f, 13.5f, Hud.Tufo, 0.5f, Hud.Mano.Piana, SchermoLargo - 24f);
                    Tasti(m_telScelta == 0 ? "Chiama" : "Nascondi", "Indietro");
                    break;
                case Pagina.Suoneria: Intesta("Suoneria"); DisegnaSuoneria(save, sfondo); Tasti("Scegli", "Indietro"); break;
                case Pagina.Linea: DisegnaLinea(); break;
            }
            Segnale(m_pagina != Pagina.Casa);
            var corpo = Hud.Immagine(gino ? "telefono_gino" : "telefono_uccio");
            if (corpo != null) GUI.DrawTexture(m_telCorpo, corpo);
        }

        static readonly string[] s_carte = { "telefono_sfondo_1", "telefono_sfondo_2", "telefono_sfondo_3" },
            s_carteScure = { "telefono_sfondo_1_scuro", "telefono_sfondo_2_scuro", "telefono_sfondo_3_scuro" };

        /// <summary>Una riga di testo: x è l'inizio (al 0), il mezzo (0.5) o la fine (1); yc il mezzo in altezza.</summary>
        void Dici(string s, float x, float yc, float corpo, Color colore, float al = 0f, Hud.Mano mano = Hud.Mano.Forte, float largo = SchermoLargo)
        {
            var dove = al == 0f ? TextAnchor.MiddleLeft : al == 1f ? TextAnchor.MiddleRight : TextAnchor.MiddleCenter;
            Hud.Testo(s, Tel(x - al * largo, yc - corpo, largo, corpo * 2f), corpo * m_telK, colore, dove, mano);
        }

        void Tondo(Texture2D volto, float cx, float cy, float lato, Color anello)
        {
            float g = lato * 0.5f + Mathf.Max(1.2f, lato * 0.022f);
            Hud.Arrotondato(Tel(cx - g, cy - g, g * 2f, g * 2f), anello, g * m_telK);
            if (volto != null) GUI.DrawTexture(Tel(cx - lato * 0.5f, cy - lato * 0.5f, lato, lato), volto);
        }

        /// <summary>Al posto della faccia, lo stemma della marca; le marche che non ce l'hanno, la lettera.</summary>
        void Stemma(RigaTel r, float cx, float cy, float lato)
        {
            Tondo(null, cx, cy, lato, s_anello);
            Hud.Arrotondato(Tel(cx - lato * 0.5f, cy - lato * 0.5f, lato, lato), new Color32(62, 50, 42, 255), lato * 0.5f * m_telK);
            if (r.volto == null) { Hud.Scritta(r.iniziale, m_telX + cx * m_telK, m_telY + (cy + lato * 0.2f) * m_telK, lato * 0.42f * m_telK, Hud.Tufo, 0.5f); return; }
            float k = lato * 0.72f / Mathf.Max(r.volto.width, r.volto.height), l = r.volto.width * k, a = r.volto.height * k;
            GUI.color = r.auto.fatta ? new Color(1f, 1f, 1f, 0.45f) : Color.white;
            GUI.DrawTexture(Tel(cx - l * 0.5f, cy - a * 0.5f, l, a), r.volto);
            GUI.color = Color.white;
        }

        void Icona(int quale, float cx, float cy, float lato, Color colore)
        {
            var foglio = Hud.Immagine("telefono_icone");
            if (foglio == null) return;
            GUI.color = colore;
            GUI.DrawTextureWithTexCoords(Tel(cx - lato * 0.5f, cy - lato * 0.5f, lato, lato), foglio, new Rect(quale / 9f, 0f, 1f / 9f, 1f));
            GUI.color = Color.white;
        }

        /// <summary>Una piastrella smaltata: 0-2 le app, 3 rispondi, 4 riaggancia.</summary>
        void Piastrella(int quale, float cx, float cy, float lato)
        {
            var foglio = Hud.Immagine("telefono_app");
            float l = lato * (176f / 150f);         // nel foglio attorno alla piastrella c'è un po' d'aria
            if (foglio != null) GUI.DrawTextureWithTexCoords(Tel(cx - l * 0.5f, cy - l * 0.5f, l, l), foglio, new Rect(quale / 5f, 0f, 1f / 5f, 1f));
        }

        void Segnale(bool conOra)
        {
            if (conOra) Dici(m_telOra, 17f, 13.5f, 12.5f, Hud.Panna);
            Dici("Vento", SchermoLargo - 33f, 13.5f, 11.5f, Hud.Panna, 1f);
            for (int i = 0; i < 4; i++) Hud.Arrotondato(Tel(SchermoLargo - 29f + i * 3.9f, 14.5f - i * 2.1f, 2.7f, 3f + i * 2.1f), Hud.Panna, 0.7f * m_telK);
        }

        void Intesta(string titolo)
        {
            Hud.Scritta(titolo, m_telX + 14f * m_telK, m_telY + 52f * m_telK, 17.5f * m_telK, Hud.Tufo);
            Hud.Arrotondato(Tel(12f, 60f, SchermoLargo - 24f, 1f), new Color(0.47f, 0.376f, 0.25f), 0f);
        }

        /// <summary>In fondo allo schermo: i pulsanti da usare.</summary>
        void Tasti(string si, string no, float y = SchermoAlto - 15f)
        {
            bool pad = Comandi.UsaPad;
            string tastoSi = Comandi.Nome(pad ? KeyCode.Return : KeyCode.Mouse0), tastoNo = Comandi.Nome(pad ? KeyCode.Backspace : KeyCode.Mouse1);
            float k = m_telK, alto = 13f * k, corpo = 12.5f * k, aria = 3f * k, stacco = 12f * k;
            float Largo(string tasto, string testo) => testo == null ? 0f : Hud.LargaTasto(tasto, alto) + aria + Hud.LargaRiga(testo, corpo, Hud.Mano.Piana);
            float tutto = Largo(tastoSi, si) + Largo(tastoNo, no) + (si != null && no != null ? stacco : 0f), x = m_telX + (SchermoLargo * k - tutto) * 0.5f;
            if (Tocco.Attivo)
            {
                // col tocco le due scritte sono pulsanti: ognuna prende la sua parte del fondo del telefono, cornice compresa (una scritta sola, tutto)
                float fine = SchermoLargo + SchermoDa, su = y - 17f, giu = SchermoAlto + SchermoDa - su;
                float meta = si == null ? -SchermoDa : no == null ? fine : (x + Largo(tastoSi, si) + stacco * 0.5f - m_telX) / k;
                if (si != null) Toccabile(-SchermoDa, su, meta + SchermoDa, giu, ToccoSi);
                if (no != null) Toccabile(meta, su, fine - meta, giu, ToccoNo);
            }
            void Uno(string tasto, string testo)
            {
                if (testo == null) return;
                float w = Hud.Tasto(tasto, x, m_telY + y * k, alto);
                Hud.Testo(testo, new Rect(x + w + aria, m_telY + (y - 10f) * k, 200f * k, 20f * k), corpo, s_tenue, TextAnchor.MiddleLeft, Hud.Mano.Piana);
                x += Largo(tasto, testo) + stacco;
            }
            Uno(tastoSi, si);
            Uno(tastoNo, no);
        }

        void DisegnaCasa(SalentoSave save)
        {
            const float mezzo = SchermoLargo * 0.5f;
            Hud.Scritta(m_telOra, m_telX + mezzo * m_telK, m_telY + 78f * m_telK, 34f * m_telK, Hud.Tufo, 0.5f);
            Dici(m_telLuogo, mezzo, 93f, 15f, Hud.Panna, 0.5f, Hud.Mano.Piana, SchermoLargo - 20f);
            if (save.chiamate.Count > 0)
            {
                // l'ultima chiamata: la riga è scritta "chi|tipo|ora"
                if (m_ultima != save.chiamate[0])
                {
                    m_ultima = save.chiamate[0];
                    var p = m_ultima.Split('|');
                    m_ultimaChi = Telefono.Nome(p[0]);
                    m_ultimaVolto = Telefono.Volto(p[0]);
                    m_ultimaQuando = (p[1] == "f" ? "Chiamata fatta, " : "Ti ha chiamato, ") + p[2];
                }
                Hud.Arrotondato(Tel(9f, 116f, SchermoLargo - 18f, 50f), new Color(0.10f, 0.066f, 0.05f, 0.72f), 12f * m_telK);
                Tondo(m_ultimaVolto, 32f, 141f, 32f, s_anello);
                Dici(m_ultimaChi, 55f, 132f, 14.5f, Hud.Tufo, 0f, Hud.Mano.Forte, SchermoLargo - 72f);
                Dici(m_ultimaQuando, 55f, 149f, 12.5f, Hud.Panna, 0f, Hud.Mano.Piana, SchermoLargo - 72f);
            }
            for (int i = 0; i < s_app.Length; i++)
            {
                bool qui = i == m_telScelta;
                float cx = mezzo + (i - 1) * 62f, lato = qui ? 50f : 45f, h = lato + 6.8f;
                if (qui) Hud.Arrotondato(Tel(cx - h * 0.5f, 250f - h * 0.5f, h, h), Hud.Tufo, (lato * 0.27f + 3.4f) * m_telK);
                Piastrella(i, cx, 250f, lato);
                Dici(s_app[i], cx, 286f, 12.4f, qui ? Hud.Tufo : Hud.Panna, 0.5f, qui ? Hud.Mano.Forte : Hud.Mano.Piana, 62f);
                Toccabile(cx - 31f, 218f, 62f, 84f, i);         // l'icona col suo nome
            }
            // sotto, chi si può chiamare al volo
            Hud.Arrotondato(Tel(8f, 306f, SchermoLargo - 16f, 76f), new Color(0.10f, 0.066f, 0.05f, 0.62f), 16f * m_telK);
            for (int i = 0; i < m_righeTel.Count; i++)
            {
                bool qui = i + s_app.Length == m_telScelta;
                float cx = mezzo + (i - (m_righeTel.Count - 1) * 0.5f) * 43f;
                Tondo(m_righeTel[i].volto, cx, 336f, qui ? 39f : 35f, qui ? Hud.Tufo : s_anello);
                Dici(m_righeTel[i].nome, cx, 367f, 11.8f, qui ? Hud.Tufo : Hud.Panna, 0.5f, qui ? Hud.Mano.Forte : Hud.Mano.Piana, 43f);
                Toccabile(cx - 21.5f, 304f, 43f, 80f, i + s_app.Length);
            }
            Tasti(m_telScelta < s_app.Length ? "Apri" : "Chiama", "Metti via");
        }
        string m_ultima, m_ultimaChi, m_ultimaQuando;
        Texture2D m_ultimaVolto;

        /// <summary>Le righe di rubrica, chiamate e paesi: quelle che ci stanno, attorno a quella scelta.</summary>
        void DisegnaRighe(float alta, float volto)
        {
            const float y0 = 68f, y1 = SchermoAlto - 32f;
            int stanno = Mathf.FloorToInt((y1 - y0) / alta), n = m_righeTel.Count;
            m_telPrima = Mathf.Clamp(m_telPrima, m_telScelta - stanno + 1, m_telScelta);
            m_telRigaAlta = alta * m_telK;
            m_telStanno = stanno;
            for (int i = m_telPrima; i < n && i < m_telPrima + stanno; i++)
            {
                var r = m_righeTel[i];
                bool qui = i == m_telScelta;
                float y = y0 + (i - m_telPrima) * alta, x = volto > 0f ? volto + 20f : 16f, fine = SchermoLargo - (n > stanno ? 14f : 10f);
                Toccabile(-SchermoDa, y - 2f, Largo, alta, i);      // tutta la riga, da un bordo all'altro del telefono
                if (qui) Hud.Arrotondato(Tel(7f, y, fine - 5f, alta - 4f), Hud.Tufo, Mathf.Min(12f, alta * 0.25f) * m_telK);
                else if (i > m_telPrima && i != m_telScelta + 1) Hud.Arrotondato(Tel(x, y - 2.3f, fine - x, 0.7f), new Color(0.36f, 0.29f, 0.204f), 0f);
                Color nome = qui ? s_inchiostro : Hud.Panna, sotto = qui ? new Color32(96, 58, 28, 255) : s_tenue, destra = r.caro ? (qui ? new Color32(176, 34, 22, 255) : Hud.Rosso) : qui ? new Color32(140, 52, 24, 255) : new Color32(214, 176, 104, 255);
                float yc = y + (alta - 4f) * 0.5f;
                if (r.auto != null) Stemma(r, 12f + volto * 0.5f, yc, volto);
                else if (volto > 0f) Tondo(r.volto, 12f + volto * 0.5f, yc, volto, qui ? new Color32(120, 60, 30, 255) : s_anello);
                if (volto > 40f)            // la rubrica: nome, che fa, quanto costa
                {
                    Dici(r.nome, x, yc - 14f, 17f, nome, 0f, Hud.Mano.Forte, fine - x - (qui ? 22f : 2f));
                    Dici(r.sotto, x, yc + 3f, 12.6f, sotto, 0f, Hud.Mano.Piana, fine - x - 4f);
                    Dici(r.destra, x, yc + 17.5f, 12f, destra);
                    if (r.icona == IcSpunta) Icona(IcSpunta, fine - 12f, yc, 18f, qui ? new Color32(52, 104, 40, 255) : Hud.Verde);
                    else if (qui) Icona(r.icona >= 0 ? r.icona : IcCornetta, fine - 10f, yc - 13f, 16f, destra);
                }
                else if (volto > 0f)        // le chiamate
                {
                    Dici(r.nome, x, yc - 9f, 15.5f, nome, 0f, Hud.Mano.Forte, fine - x - 4f);
                    Icona(r.icona, x + 5.5f, yc + 9f, 12f, r.icona == IcFatta ? sotto : qui ? new Color32(52, 104, 40, 255) : Hud.Verde);
                    Dici(r.sotto, x + 15f, yc + 9f, 12.6f, sotto, 0f, Hud.Mano.Piana, fine - x - 18f);
                }
                else                        // i paesi del taxi
                {
                    Dici(r.nome, x, yc - 7f, 15.5f, nome, 0f, Hud.Mano.Forte, fine - x - 46f);
                    Dici(r.sotto, x, yc + 8.5f, 12f, sotto, 0f, Hud.Mano.Piana);
                    Dici(r.destra, fine - 7f, yc, 15f, destra, 1f);
                }
            }
            if (n <= stanno) return;
            float giro = y1 - y0 - 8f, asta = giro * stanno / n;
            Hud.Arrotondato(Tel(SchermoLargo - 8.5f, y0 + 2f + (giro - asta) * m_telPrima / (n - stanno), 2.4f, asta), new Color32(214, 176, 104, 255), 1.2f * m_telK);
        }

        void DisegnaSuoneria(SalentoSave save, int sfondo)
        {
            float y = 68f;
            void Titolo(string s) { Dici(s, 16f, y + 8f, 12.5f, s_tenue, 0f, Hud.Mano.Piana); y += 19f; }
            void Voce(int i, string nome, bool in_uso, float alta, int icona, Texture2D carta)
            {
                bool qui = i == m_telScelta;
                Color colore = qui ? s_inchiostro : Hud.Panna;
                if (qui) Hud.Arrotondato(Tel(7f, y, SchermoLargo - 14f, alta - 3f), Hud.Tufo, 10f * m_telK);
                float yc = y + (alta - 3f) * 0.5f;
                if (icona >= 0) Icona(icona, 26f, yc, 18f, qui ? new Color32(120, 52, 24, 255) : new Color32(214, 176, 104, 255));
                else if (carta != null) GUI.DrawTextureWithTexCoords(Tel(13f, y + 3.5f, 54f, alta - 10f), carta, new Rect(0f, 0.36f, 1f, (alta - 10f) / 54f * SchermoLargo / SchermoAlto));
                Dici(nome, icona >= 0 ? 44f : 77f, yc, 16f, colore);
                if (in_uso) Icona(IcSpunta, SchermoLargo - 24f, yc, 17f, qui ? new Color32(52, 104, 40, 255) : Hud.Verde);
                Toccabile(-SchermoDa, y - 1.5f, Largo, alta, i);
                y += alta;
            }
            Titolo("Quando chiamano");
            for (int i = 0; i < s_suonerie.Length; i++) Voce(i, s_suonerie[i], save.suoneria == i, 36f, 1 + i, null);
            y += 5f;
            Titolo("Sfondo");
            for (int i = 0; i < s_sfondi.Length; i++) Voce(i + s_suonerie.Length, s_sfondi[i], sfondo == i, 50f, -1, Hud.Immagine(s_carte[i]));
        }

        /// <summary>Durante la telefonata: faccia, nome e tempo stanno nella metà di sopra, quella che spunta nelle missioni.</summary>
        void DisegnaLinea()
        {
            const float mezzo = SchermoLargo * 0.5f;
            if (m_linea == StatoLinea.Squilla || m_linea == StatoLinea.Chiama)
                for (int i = 0; i < 2; i++)         // due onde che si allargano dalla faccia
                {
                    float t = Mathf.Repeat(Time.unscaledTime * 0.8f + i * 0.5f, 1f), g = 52f + 26f * t;
                    Hud.Arrotondato(Tel(mezzo - g, 90f - g, g * 2f, g * 2f), new Color(1f, 0.86f, 0.57f, 0.30f * (1f - t)), g * m_telK);
                }
            Tondo(Telefono.Volto(m_lineaChi), mezzo, 90f, 104f, s_anello);
            string nome = Telefono.Nome(m_lineaChi);
            float cap = 20f * m_telK;
            cap = Mathf.Min(cap, cap * (SchermoLargo - 20f) * m_telK / Mathf.Max(1f, Hud.LargaScritta(nome, cap)));
            Hud.Scritta(nome, m_telX + mezzo * m_telK, m_telY + 178f * m_telK, cap, Hud.Tufo, 0.5f);

            if (m_linea == StatoLinea.InLinea)
            {
                int secondi = Mathf.Max(0, Mathf.FloorToInt(Time.time - m_lineaDa));
                if (secondi != m_lineaSecondi) { m_lineaSecondi = secondi; m_lineaTesto = $"in linea  {secondi / 60}:{secondi % 60:00}"; }
                Icona(IcCornetta, mezzo - 36f, 194f, 13f, Hud.Verde);
                Dici(m_lineaTesto, mezzo - 26f, 194f, 14.5f, new Color32(176, 222, 160, 255));
            }
            else
                Dici(m_linea == StatoLinea.Squilla ? "ti sta chiamando" : m_linea == StatoLinea.Chiama ? "sto chiamando" : m_linea == StatoLinea.Finita ? "chiamata finita" : "non risponde",
                    mezzo, 194f, 14.5f, m_linea == StatoLinea.Muto ? Hud.Rosso : Hud.Panna, 0.5f);
            if (!m_tel) return;

            if (m_nota != null)
            {
                Hud.Arrotondato(Tel(9f, 222f, SchermoLargo - 18f, 58f), new Color(0.05f, 0.032f, 0.024f, 0.7f), 12f * m_telK);
                Icona(IcMappa, 30f, 251f, 24f, Hud.Tufo);
                Dici(m_nota, 48f, 242f, 16f, Hud.Tufo, 0f, Hud.Mano.Forte, SchermoLargo - 66f);
                Dici(m_notaSotto, 48f, 260f, 13f, Hud.Panna, 0f, Hud.Mano.Piana, SchermoLargo - 66f);
            }
            if (m_linea == StatoLinea.Finita || m_linea == StatoLinea.Muto) { Tasti(null, "Metti via"); return; }
            Piastrella(4, mezzo, 330f, 54f);
            Toccabile(mezzo - 34f, 296f, 68f, 68f, ToccoNo);        // la cornetta rossa riaggancia
            Tasti(m_linea == StatoLinea.InLinea ? "Avanti" : null, "Riaggancia");
        }
    }
}
