using System.Collections;
using System.Collections.Generic;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// I guai: cacciare chi c'è (e i suoi amici), difendere il parcheggio quando torna, svuotare il marsupio prima che arrivi il vigile.
    /// Chi telefona è quello che ci sta: succede solo quando si è nei paraggi di Gallipoli, mai durante una missione o un lavoro.
    /// </summary>
    public partial class GuerraParcheggi
    {
        const float Chiama = 3500f;                      // più lontano di così non chiama nessuno: non si attraversa il Salento per un parcheggio
        const float Presente = 200f;                     // e se si è già lì, i guai aspettano
        const float Mischia = 40f, Fuga = 120f;          // l'attacco comincia quando si arriva; chi si allontana ha perso
        const float Respiro = 75f, Andatura = 14f;       // secondi per arrivare: questi, più la strada a cinquanta all'ora

        enum Guaio { Niente, Attacco, Vigili }
        Guaio m_guaio;
        Lotto m_dove;
        float m_scadenza, m_dal, m_respiro = 3f;         // m_respiro: ore di gioco prima che possa capitarne un altro
        Coroutine m_chiamata;

        readonly List<PedAI> m_amici = new List<PedAI>();
        readonly List<MissionMarker> m_frecce = new List<MissionMarker>();
        Ped m_vecchio;                                   // il padrone che è tornato
        PedAI m_luiAi;                                   // il proprio uomo, quando si batte
        Ped m_vigile;
        bool m_arriva;                                   // il vigile sta andando da lui

        /// <summary>C'è un parcheggio da raggiungere: le mappe portano lì, e gli altri obiettivi aspettano.</summary>
        public static bool Urge => Instance != null && Instance.m_guaio != Guaio.Niente && Instance.m_scadenza < float.MaxValue && Instance.Conta;
        public static Vector3? Meta => Urge ? Instance.m_dove.posto : (Vector3?)null;

        // ------------------------------------------------------------------ cacciarlo

        /// <summary>Una parola di troppo, e lui chiama gli amici.</summary>
        IEnumerator Lite(Ped me)
        {
            var lui = m_lui;
            yield return Parlano(m_qui.p.padrone.caccia, me);
            bool regge = lui != null && lui == m_lui && !me.IsDead && Metri(me.transform.position, m_qui.posto) < Fuga;
            m_fase = Fase.Normale;
            m_scena = null;
            if (regge) Botte(me);
        }

        /// <summary>L'hanno toccato senza dire niente: se è il padrone si comincia lo stesso, se è il proprio uomo scappa.</summary>
        void Colpito(Ped me)
        {
            if (m_lui.LastAttacker != me) { m_lui.Health = m_lui.MaxHealth; return; }      // un'auto del traffico
            if (!m_qui.S.mio) { Botte(me); return; }
            Molla();
            Congeda(m_lui, true);
            m_lui = null;
            m_vuoto = true;
        }

        void Botte(Ped me)
        {
            Molla();
            m_vicino = false;
            m_fase = Fase.Botte;
            ArrivanoAmici(m_qui, m_posa, 16f, 45f);
            foreach (var a in m_amici) Contro(a, me);
        }

        void ArrivanoAmici(Lotto l, Vector3 attorno, float min, float max)
        {
            foreach (var a in l.p.padrone.amici)
            {
                Vector3 p = Spunta(attorno, min, max);
                var ai = PedAI.Spawn(a.model, p, Quaternion.LookRotation(Piano(attorno - p) + Vector3.forward * 0.01f));
                ai.gameObject.AddComponent<BountyTargetTag>();          // fra abusivi non si chiama nessuno
                ai.MyPed.Weapon = a.arma;
                ai.StartIdling();
                m_amici.Add(ai);
            }
        }

        void Contro(PedAI chi, Ped bersaglio)
        {
            chi.StartChasing(bersaglio);
            m_frecce.Add(MissionMarker.Follow(chi.transform, MissionMarker.Kind.Enemy));
        }

        int InPiedi()
        {
            int n = 0;
            foreach (var a in m_amici) if (a != null && !a.MyPed.IsDead) n++;
            return n;
        }

        /// <summary>Tutti a terra: il padrone dice la sua e se ne va.</summary>
        void Cacciato(Ped me)
        {
            var l = m_qui;
            Sciogli();
            m_fase = Fase.Normale;
            if (m_lui != null && !m_lui.IsDead) Dichiara(Parcheggi.Righe(l.p.padrone.perde, l.p.padrone.nome, 0), m_lui);
            Preso(l, false);
        }

        /// <summary>Una riga di chi sta andando via: non aspetta risposta.</summary>
        static void Dichiara(List<DialogueLine> righe, Ped chi)
        {
            if (righe.Count == 0) return;
            MissionManager.Instance.ShowSubtitle(righe[0]);
            var faccia = Faccia.Of(chi);
            if (faccia != null) faccia.Parla(righe[0].text, righe[0].Durata);
        }

        /// <summary>Quelli delle botte non servono più: chi è in piedi resta lì finché lo si guarda.</summary>
        void Sciogli()
        {
            foreach (var f in m_frecce) if (f != null) Destroy(f.gameObject);
            m_frecce.Clear();
            foreach (var a in m_amici)
            {
                if (a == null) continue;
                if (!a.MyPed.IsDead) a.StartIdling();
                CavalloDiRitorno.PoiVia(a.gameObject);
            }
            m_amici.Clear();
            Congeda(m_vecchio, true);
            m_vecchio = null;
            if (m_luiAi != null)
            {
                m_luiAi.StartIdling();
                Destroy(m_luiAi);
            }
            m_luiAi = null;
            if (m_lui != null && !m_lui.IsDead) m_lui.Health = m_lui.MaxHealth;      // si riprende: se no sembra che l'abbiano appena colpito
        }

        // ------------------------------------------------------------------ quattro volte al secondo

        void Guai(Ped me, bool libero)
        {
            if (m_qui != null && (m_fase == Fase.Botte || m_fase == Fase.Difesa))
            {
                bool lontano = Metri(me.transform.position, m_qui.posto) > Fuga;
                if (m_fase == Fase.Difesa)
                {
                    if (lontano) Perso();
                    else if (InPiedi() == 0) Difeso(me);
                }
                else if (lontano)
                {
                    Avvisa("Te ne sei andato: il parcheggio resta suo", 5f);
                    Sciogli();
                    m_fase = Fase.Normale;
                }
                else if (InPiedi() == 0) Cacciato(me);
                return;
            }
            if (m_guaio == Guaio.Attacco) { Attacco(me); return; }
            if (m_guaio == Guaio.Vigili) { Vigili(me); return; }
            if (libero && m_fase == Fase.Normale && m_respiro <= 0f) Capita(me);
        }

        /// <summary>Niente lavori, niente carte, niente carabinieri: si può rispondere al telefono.</summary>
        static bool Tranquillo(Ped me) => !PlayerController.UiOpen && !PlayerController.CutsceneActive && !PlayerController.TelefonoAperto && !PlayerController.Seduto && !SalaSlotInterno.Dentro
            && !MissionHUD.IsShowingDialogue && !me.IsInPlane && !me.IsSwimming && (WantedSystem.Instance == null || WantedSystem.Instance.Stars == 0) && !SalentoJobs.Meta.HasValue
            && (SalentoJobs.Instance == null || !SalentoJobs.Instance.Active) && (CavalloDiRitorno.Instance == null || !CavalloDiRitorno.Instance.Fissato)
            && (SalentoActivities.Instance == null || SalentoActivities.Instance.GetActiveBountyPositions().Count == 0);

        void Capita(Ped me)
        {
            var cielo = SalentoAtmosphere.Instance;
            if (cielo == null || !Tranquillo(me)) return;
            foreach (var l in m_lotti)
            {
                var s = l.S;
                if (!s.mio || s.prossimo > 0f) continue;
                float d = Metri(me.transform.position, l.posto);
                if (d < Presente || d > Chiama) continue;
                bool vigili = s.sacca >= 30f && cielo.Hours >= 9f && cielo.Hours < 20f && m_caso.Next(100) < Parcheggi.R.vigili;
                if (!vigili && (cielo.Hours < 10f || cielo.Hours >= 23f)) continue;
                m_guaio = vigili ? Guaio.Vigili : Guaio.Attacco;
                m_dove = l;
                m_scadenza = float.MaxValue;
                m_chiamata = StartCoroutine(Telefonata(vigili ? l.p.mio.vigili : l.p.mio.attacco, me, l));
                return;
            }
        }

        /// <summary>Chiama il proprio uomo; il tempo per arrivare parte quando riaggancia.</summary>
        IEnumerator Telefonata(List<DialogueLine> righe, Ped me, Lotto l)
        {
            var mm = MissionManager.Instance;
            mm.Squilla(l.Mio + " (al telefono)");
            yield return new WaitForSeconds(1.4f);
            foreach (var r in Parcheggi.Righe(righe, l.Mio, 0, true))
            {
                mm.ShowSubtitle(r);
                yield return new WaitForSeconds(r.Durata + 0.1f);
            }
            mm.Riaggancia();
            m_chiamata = null;
            if (m_dove != l) yield break;                  // era per dire che è andata male
            float metri = TrafficManager.Network.Lunghezza(me.transform.position, l.posto, 9000f);
            if (metri < 0f) metri = Metri(me.transform.position, l.posto) * 1.5f;
            m_scadenza = Time.time + Respiro + metri / Andatura;
            m_dal = Time.time;
        }

        // ------------------------------------------------------------------ il vecchio padrone è tornato

        void Attacco(Ped me)
        {
            float d = Metri(me.transform.position, m_dove.posto);
            if (d > Mischia && Time.time > m_scadenza) { Perso(); return; }
            if (m_qui != m_dove || m_lui == null && !m_vuoto) return;
            if (m_amici.Count == 0)
            {
                // gli stanno già attorno quando si arriva
                m_vecchio = Ped.Spawn(m_dove.p.padrone.model, Accosto(m_posa, 2f), Quaternion.LookRotation(-m_dove.guarda));
                ArrivanoAmici(m_dove, m_posa, 3f, 7f);
            }
            if (d > Mischia) return;
            m_fase = Fase.Difesa;
            m_scadenza = float.MaxValue;
            Molla();
            if (m_vecchio != null) Dichiara(Parcheggi.Righe(m_dove.p.padrone.torna, m_dove.p.padrone.nome, 0), m_vecchio);
            if (m_lui != null)
            {
                m_lui.MaxHealth = m_lui.Health = 220f;
                m_luiAi = m_lui.gameObject.AddComponent<PedAI>();
                m_luiAi.Recruit(me);
            }
            // uno se la prende con lui, gli altri con chi è appena arrivato
            for (int i = 0; i < m_amici.Count; i++) Contro(m_amici[i], i == 0 && m_lui != null && m_amici.Count > 1 ? m_lui : me);
        }

        Vector3 Accosto(Vector3 p, float r) => SalentoWorld.Instance.FindFreeSpot(p + Quaternion.Euler(0f, m_caso.Next(360), 0f) * Vector3.forward * r, 0.5f, 8f) + Vector3.up * 0.1f;

        void Difeso(Ped me)
        {
            var l = m_dove;
            var s = l.S;
            Sciogli();
            m_fase = Fase.Normale;
            s.vinte++;
            Finito(Parcheggi.Pausa(s, m_caso));
            SalentoAudio.PlayUi("ui_ok");
            Avvisa($"{l.p.nome}: ancora tuo", 5f);
            if (m_lui != null && !m_lui.IsDead && Metri(me.transform.position, m_lui.transform.position) < 13f) m_scena = StartCoroutine(Dice(l.p.mio.salvo, me));
        }

        /// <summary>Non si è arrivati, o si è scappati: il parcheggio torna a quello di prima, con tutto l'incasso.</summary>
        void Perso()
        {
            var l = m_dove;
            var s = l.S;
            Sciogli();
            m_fase = Fase.Normale;
            s.mio = s.comprato = false;
            s.sacca = s.pagato = 0f;
            s.vinte = 0;
            Finito(0f);
            if (m_qui == l) { Congeda(m_lui, true); m_lui = null; }
            Avvisa($"{l.p.nome}: se l'è ripreso {l.p.padrone.nome}", 7f);
            var me = Ped.Instance;
            if (me != null && !me.IsDead && !SalentoGame.InArresto && MissionManager.Instance.ActiveMission == null) m_chiamata = StartCoroutine(Telefonata(l.p.mio.perso, me, l));
        }

        void Finito(float ore)
        {
            m_dove.S.prossimo = ore;
            m_respiro = Parcheggi.R.respiro;
            m_guaio = Guaio.Niente;
            m_dove = null;
            Save.Store();
        }

        // ------------------------------------------------------------------ i vigili

        void Vigili(Ped me)
        {
            bool qui = m_qui == m_dove && m_lui != null && !m_lui.IsDead;
            if (m_fase == Fase.Parlano) return;                        // stanno parlando
            bool scaduto = Time.time > m_scadenza;
            if (!qui || Metri(me.transform.position, m_dove.posto) > Compare)
            {
                if (scaduto) Controllato(false);
                return;
            }
            if (m_vigile == null)
            {
                m_vigile = Ped.Spawn(Parcheggi.R.vigile.model, Spunta(m_posa, 35f, 75f), Quaternion.identity);
                m_arriva = false;
            }
            if (m_vigile.IsDead || m_vigile.Health < m_vigile.MaxHealth) { Controllato(false, true); return; }
            // si avvicina guardando le auto; quando il tempo è finito, o non c'è più niente da trovare, va dritto da lui
            if (!m_arriva && (scaduto || m_dove.S.sacca < 1f)) { m_arriva = true; m_scadenza = Mathf.Min(m_scadenza, Time.time + 40f); m_dal = Time.time; }
            if (!m_arriva) return;
            float d = Metri(m_vigile.transform.position, m_lui.transform.position);
            if (d < 2.4f) m_scena = StartCoroutine(Controllo(me));
            else if (scaduto && Time.time > m_dal + 45f) Controllato(false);     // si è perso fra le auto
        }

        /// <summary>Il vigile e quello che aspetta il treno: chi gioca guarda.</summary>
        IEnumerator Controllo(Ped me)
        {
            m_fase = Fase.Parlano;
            var lui = m_lui;
            var vigile = m_vigile;
            string nome = m_dove.Mio;
            int sacca = Mathf.FloorToInt(m_dove.S.sacca);
            var righe = Parcheggi.Righe(m_dove.p.mio.controllo, nome, sacca);
            if (sacca > 0) righe.AddRange(Parcheggi.Righe(Parcheggi.R.vigile.prende, nome, sacca));
            if (Metri(me.transform.position, lui.transform.position) < 30f)
                yield return CavalloDiRitorno.Dicono(righe, nome, lui, vigile, () => m_guaio == Guaio.Vigili && lui != null && vigile != null && !lui.IsDead && !vigile.IsDead && vigile.Health >= vigile.MaxHealth);
            m_scena = null;
            m_fase = Fase.Normale;
            if (m_guaio == Guaio.Vigili) Controllato(true);
        }

        /// <param name="parlato">Il vigile l'ha trovato: si è visto com'è andata.</param>
        /// <param name="scappa">Il vigile se l'è data a gambe: non sequestra niente.</param>
        void Controllato(bool parlato, bool scappa = false)
        {
            var l = m_dove;
            var s = l.S;
            int sacca = Mathf.FloorToInt(s.sacca);
            if (scappa) { }
            else if (sacca > 0)
            {
                s.sacca = 0f;
                Avvisa($"{l.p.nome}: il vigile ha sequestrato {Hud.Euro(sacca)}", 6f);
            }
            else if (parlato) Avvisa("Il vigile se ne va a mani vuote", 5f);
            MandaVigile(scappa);
            Finito(Parcheggi.Pausa(s, m_caso));
        }

        void MandaVigile(bool fretta)
        {
            Congeda(m_vigile, fretta);
            m_vigile = null;
            m_arriva = false;
        }

        /// <summary>Ogni fotogramma: il vigile cammina, e chi è tornato sta a braccia conserte davanti a lui.</summary>
        void MuoviAltri()
        {
            if (m_vecchio != null && !m_vecchio.IsDead)
            {
                var guarda = m_fase == Fase.Difesa || m_lui == null ? Ped.Instance : m_lui;
                m_vecchio.Heading = Piano(guarda.transform.position - m_vecchio.transform.position).normalized;
            }
            if (m_vigile == null || m_vigile.IsDead || m_lui == null) return;
            Vector3 v = Piano(m_lui.transform.position - m_vigile.transform.position);
            if (m_arriva && m_fase != Fase.Parlano && v.magnitude > 2f)
            {
                m_vigile.Heading = Vector3.zero;
                m_vigile.Movement = m_vigile.PathDirection(m_lui.transform.position) * 0.8f;
                return;
            }
            m_vigile.Movement = Vector3.zero;
            if (v.sqrMagnitude > 0.05f) m_vigile.Heading = v.normalized;
        }

        // ------------------------------------------------------------------ interrotti

        /// <summary>È partita una missione, o chi gioca è finito in ospedale o in caserma. Le missioni rimandano tutto; la rissa persa è persa.</summary>
        void Interrompi(bool missione)
        {
            if (m_scena != null) { StopCoroutine(m_scena); m_scena = null; }
            if (m_chiamata != null) { StopCoroutine(m_chiamata); m_chiamata = null; if (!missione) MissionManager.Instance.Riaggancia(); }
            if (Ped.Instance != null) Ped.Instance.IsTalking = false;
            if (m_lui != null) m_lui.IsTalking = false;
            bool persa = m_fase == Fase.Difesa && !missione;
            Molla();
            if (persa) { Perso(); return; }
            Sciogli();
            MandaVigile(false);
            m_fase = Fase.Normale;
            if (m_guaio != Guaio.Niente) Finito(Parcheggi.R.respiro);
        }

        // ------------------------------------------------------------------ schermo

        string m_testo;
        int m_testoN = -1;

        /// <summary>Si vede appena chiamati, da vicino e quando manca poco: chi ha deciso di non andarci non se lo tiene davanti.</summary>
        bool Conta => m_fase == Fase.Difesa || Time.time - m_dal < 25f || m_scadenza - Time.time < 30f || (Ped.Instance != null && Metri(Ped.Instance.transform.position, m_dove.posto) < 900f);

        void DisegnaGuaio(Ped me)
        {
            if (SalentoJobs.Instance != null && SalentoJobs.Instance.Active) return;
            if (m_fase == Fase.Botte || m_fase == Fase.Difesa)
            {
                int n = InPiedi();
                if (n == 0) return;
                if (n != m_testoN) { m_testoN = n; m_testo = $"<color=#ff9e66>Stendi</color> i suoi amici: ne restano {Hud.Numero(n)}"; }
                Hud.Obiettivo(m_testo, null, 0f, -1f);
                return;
            }
            if (!Urge) return;
            bool preso = m_guaio == Guaio.Vigili && m_dove.S.sacca < 1f;
            int quale = 100 + m_lotti.IndexOf(m_dove) * 10 + (int)m_guaio + (preso ? 5 : 0);
            if (quale != m_testoN)
            {
                m_testoN = quale;
                m_testo = m_guaio == Guaio.Attacco ? $"Difendi il parcheggio <color=#ffdb92>{m_dove.p.al}</color>"
                    : preso ? "" : $"Ritira i soldi da <color=#ffdb92>{m_dove.Mio}</color> prima del vigile";
            }
            if (preso) return;
            var (metri, gradi) = MissionHUD.Rotta(me.transform.position, m_dove.posto);
            Hud.Obiettivo(m_testo, metri, gradi, Mathf.Max(0f, m_scadenza - Time.time));
        }
    }
}
