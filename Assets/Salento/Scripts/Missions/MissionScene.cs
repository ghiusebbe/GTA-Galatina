using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Salento.Core;
using Salento.World;
using UnityEngine;

namespace Salento.Missions
{
    /// <summary>
    /// I passi "dialogue" diventano scene: la telecamera stacca su chi parla (campo, di spalle, primo piano) e si muove piano,
    /// chi parla gesticola, chi ascolta si gira e annuisce (MissionScene.Corpo.cs), e le "actions" di ogni battuta fanno camminare, fumare, picchiare, salire in auto.
    /// Chi parla si trova col "cast" della missione (nome -> tag); il giocatore è "Uccio", o "Gino" da quando si gioca con lui (Looks.PlayerName).
    /// </summary>
    public partial class MissionManager
    {
        readonly Dictionary<Ped, Vector3> m_sceneWalk = new Dictionary<Ped, Vector3>();
        /// <summary>Chi in questa scena cammina in un modo diverso dal suo, e com'era il suo.</summary>
        readonly Dictionary<Ped, Andatura> m_sceneAndatura = new Dictionary<Ped, Andatura>();

        Ped Actor(string who)
        {
            if (string.IsNullOrEmpty(who)) return null;
            if (who == "player" || who == Looks.PlayerName) return m_playerPed;
            var go = FirstTagged(who);
            return go != null ? go.GetComponent<Ped>() : null;
        }

        Ped SpeakerPed(string name)
        {
            if (name == Looks.PlayerName) return m_playerPed;
            var cast = ActiveMission != null ? ActiveMission.cast : null;
            if (cast != null)
                foreach (var c in cast)   // lo stesso nome può stare su più tag (ninetta, ninetta_scorta): vale il primo che c'è
                    if (c.name == name) { var p = Actor(c.tag); if (p != null) return p; }
            return null;
        }

        /// <summary>È fra quelli che recitano nella missione in corso? 'lui' è null se non è (ancora) in giro.</summary>
        public bool NelCast(string nome, out Ped lui)
        {
            lui = null;
            if (ActiveMission == null || ActiveMission.cast == null || !ActiveMission.cast.Exists(c => c.name == nome)) return false;
            lui = SpeakerPed(nome);
            if (lui != null && lui.IsDead) lui = null;
            return true;
        }

        int m_stepIndex;
        /// <summary>A che passo è la missione in corso (0 = il primo).</summary>
        public int Passo => m_stepIndex;
        readonly List<Ped> m_passeggeri = new List<Ped>();

        static string Norm(string s)
        {
            if (string.IsNullOrEmpty(s)) return "";
            var sb = new System.Text.StringBuilder();
            foreach (char c in s.ToLowerInvariant().Normalize(System.Text.NormalizationForm.FormD))
                if (System.Globalization.CharUnicodeInfo.GetUnicodeCategory(c) != System.Globalization.UnicodeCategory.NonSpacingMark) sb.Append(c);
            return sb.ToString();
        }

        /// <summary>Chi parla e non è nel cast lo cerca tra i personaggi della missione: una parola del nome (4+ lettere)
        /// nel tag ("Zio Cosimo" -> cosimo, "Esattore giovane" -> esattori) o nel nome del modello ("Gino" -> Gino 'lu barista').
        /// Le voci "(al telefono)" restano senza corpo.</summary>
        void CompletaCast(MissionData m)
        {
            if (m.cast == null) m.cast = new List<CastEntry>();
            var spawn = m.steps.Where(s => s.type == "spawnPeds" && !string.IsNullOrEmpty(s.tag)).ToList();
            var nomi = m.steps.Where(s => s.type == "dialogue" && s.lines != null).SelectMany(s => s.lines).Select(l => l.speaker).Distinct().ToList();
            foreach (var name in nomi)
            {
                if (string.IsNullOrEmpty(name) || name == Looks.PlayerName || name.Contains("(") || m.cast.Any(c => c.name == name)) continue;
                var parole = Norm(name).Split(' ', '\'', '-').Where(w => w.Length >= 4).Select(w => w.Substring(0, Mathf.Min(5, w.Length))).ToList();
                if (parole.Count == 0) continue;
                foreach (var s in spawn)
                {
                    string tag = Norm(s.tag).Replace("_", "");
                    var modelli = s.model >= 0 ? new List<int> { s.model } : (s.models ?? new List<int>());
                    bool ok = parole.Any(w => tag.Contains(w)) || modelli.Any(x =>
                    {
                        var e = CharacterCatalog.GetCharacter(x);
                        string n = Norm(e != null ? e.nome : null);
                        return n.Length > 0 && parole.Any(w => n.Contains(w));
                    });
                    if (ok && !m.cast.Any(c => c.name == name && c.tag == s.tag)) m.cast.Add(new CastEntry { name = name, tag = s.tag });
                }
            }
        }

        /// <summary>L'umore dalla nota di recitazione, quando il copione non lo dice: parole chiave, il resto resta neutro.</summary>
        static string UmoreDaNota(string nota)
        {
            string n = Norm(nota);
            if (n.Length == 0) return null;
            if (n.Contains("dispera") || n.Contains("piange")) return "disperato";
            if (n.Contains("supplic") || n.Contains("implor") || n.Contains("paura") || n.Contains("senza fiato") || n.Contains("trema")) return "paura";
            if (n.Contains("urla") || n.Contains("arrabb") || n.Contains("minacc") || n.Contains("offes") || n.Contains("rabbia") || n.Contains("secc") || n.Contains("grida") || n.Contains("furios")) return "arrabbiato";
            if (n.Contains("disgust") || n.Contains("disprezz") || n.Contains("schif")) return "disgusto";
            if (n.Contains("sorpres") || n.Contains("scandaliz") || n.Contains("si accorge") || n.Contains("stupit") || n.Contains("incredul")) return "sorpreso";
            if (n.Contains("ride") || n.Contains("allegr") || n.Contains("felice") || n.Contains("entusias") || n.Contains("sorrid")) return "felice";
            if (n.Contains("triste") || n.Contains("stanc") || n.Contains("abbatt") || n.Contains("lent") || n.Contains("vergogn") || n.Contains("amar")) return "triste";
            if (n.Contains("liquida") || n.Contains("arrende") || n.Contains("annoiat") || n.Contains("spallucce") || n.Contains("come fosse normale")) return "boh";
            return null;
        }

        /// <summary>Il prossimo obiettivo di viaggio (goto/deliver) se tra qui e lì ci sono solo passi che non si fermano.</summary>
        MissionStep NextObjective()
        {
            var steps = ActiveMission != null ? ActiveMission.steps : null;
            if (steps == null) return null;
            for (int k = m_stepIndex + 1; k < steps.Count; k++)
            {
                var t = steps[k].type;
                if (t == "goto" || t == "deliver") return steps[k];
                if (t != "timer" && t != "clearTimer" && t != "spawnPeds" && t != "spawnVehicle" && t != "despawn" && t != "setHour" && t != "giveWeapon") return null;
            }
            return null;
        }

        /// <summary>Appena sali in macchina, chi parla nella prossima scena e ti sta vicino sale con te (nascosto, come l'autista).</summary>
        void Imbarca(Car car)
        {
            var steps = ActiveMission != null ? ActiveMission.steps : null;
            if (car == null || steps == null) return;
            MissionStep scena = null;
            for (int k = m_stepIndex + 1; k < steps.Count && scena == null; k++)
                if (steps[k].type == "dialogue") scena = steps[k];
            if (scena == null || scena.lines == null) return;
            foreach (var l in scena.lines)
            {
                var p = SpeakerPed(l.speaker);
                if (p == null || p == m_playerPed || p.IsDead || m_passeggeri.Contains(p) || p.IsInVehicle) continue;
                if ((p.transform.position - car.transform.position).sqrMagnitude > 40f * 40f) continue;
                var ai = p.GetComponent<PedAI>(); if (ai != null) ai.enabled = false;
                var cc = p.GetComponent<CharacterController>(); if (cc != null) cc.enabled = false;
                p.Movement = Vector3.zero;
                p.enabled = false;
                p.transform.SetParent(car.transform, false);
                p.transform.localPosition = new Vector3(-car.Seat.x, car.Seat.y, car.Seat.z - (m_passeggeri.Count > 0 ? 0.9f : 0f));
                p.transform.localRotation = Quaternion.identity;
                foreach (var rr in p.GetComponentsInChildren<Renderer>()) rr.enabled = false;
                m_passeggeri.Add(p);
            }
        }

        /// <summary>All'arrivo (o a fine missione) i passeggeri scendono e si mettono accanto alla macchina.</summary>
        void Sbarca()
        {
            int i = 0;
            foreach (var p in m_passeggeri)
            {
                if (p == null) continue;
                var car = p.transform.parent;
                p.transform.SetParent(null, true);
                if (car != null)
                    p.transform.position = SalentoWorld.Instance.FindFreeSpot(car.position + car.right * 1.8f - car.forward * (0.9f * i++), 1f);
                p.transform.rotation = Quaternion.Euler(0, p.transform.eulerAngles.y, 0);
                foreach (var rr in p.GetComponentsInChildren<Renderer>()) rr.enabled = true;
                var cc = p.GetComponent<CharacterController>(); if (cc != null) cc.enabled = true;
                p.enabled = true;
                var ai = p.GetComponent<PedAI>(); if (ai != null) ai.enabled = true;
            }
            m_passeggeri.Clear();
        }

        IEnumerator Scene(MissionStep s)
        {
            CurrentObjective = null;
            var cam = Camera.main;
            var player = m_playerPed;
            bool driving = player != null && player.CurrentVehicle != null && Mathf.Abs(player.CurrentVehicle.Speed) > 2f;
            // telefonate in auto e voci fuori campo restano sottotitoli: la scena si fa solo se qualcuno è lì vicino
            bool cine = cam != null && player != null && !driving && s.lines.Any(l =>
            {
                var p = SpeakerPed(l.speaker);
                return p != null && p != player && !p.IsDead && !m_passeggeri.Contains(p) && (p.transform.position - player.transform.position).sqrMagnitude < 40f * 40f;
            });
            if (cine)
            {
                PlayerController.CutsceneActive = true;
                player.Movement = Vector3.zero;
                player.Heading = Vector3.zero;
                player.IsRunOn = false;
                MetteViaLArma(player, s.lines);
                // l'IA resta ferma per tutta la scena (PedAI.Update esce subito): chi stava correndo o mirando si ferma qui,
                // prima delle battute, così i "cammina" e i "corri" della scena valgono ancora
                foreach (var ia in PedAI.All)
                {
                    var pd = ia != null ? ia.MyPed : null;
                    if (pd == null || pd.IsDead || pd.IsInCraft) continue;
                    pd.Movement = Vector3.zero;
                    pd.Heading = Vector3.zero;
                    pd.IsRunOn = false;
                    pd.IsCrouching = false;
                }
            }
            // chiacchiere in auto: la meta si vede subito e si guida mentre si parla
            bool inAuto = !cine && player != null && player.IsInVehicle;
            var meta = inAuto ? NextObjective() : null;
            if (meta != null)
            {
                Vector3 dove = StepPosition(meta);
                CurrentObjective = meta.text;
                CurrentTarget = dove;
                AddStepMarker(MissionMarker.Create(dove, meta.radius, MissionMarker.Kind.Destination, null));
            }
            bool serveAuto = meta != null && !string.IsNullOrEmpty(meta.vehicleTag);   // se scendi, la chiacchierata aspetta
            m_sceneWalk.Clear();
            DimenticaGesti();
            float fov = cam != null ? cam.fieldOfView : 60f;
            bool squillato = false, telefonoInMano = false;
            float side = 0f;
            Ped last = null;
            int shotN = 0;

            for (int n = 0; n < s.lines.Count; n++)
            {
                var line = s.lines[n];
                m_skipRequested = false;
                if (line.AlTelefono && line.speaker.Contains("(al telefono)") && !squillato)
                {
                    // prima telefonata della scena: squilla, Uccio (se è fermo a piedi) si porta il telefono all'orecchio
                    squillato = true;
                    onSquillo(line.speaker);     // suoneria e telefono sullo schermo: MissionHUD.Telefono.cs
                    if (player != null && !player.IsInVehicle && !cine) { player.Gesto("Telefono"); m_scenePosa[player] = "Telefono"; telefonoInMano = true; }
                    float fine = Time.time + 1.3f;
                    while (Time.time < fine) { if (CheckFail()) { EndScene(cam, fov); yield break; } yield return null; }
                }
                var sp = SpeakerPed(line.speaker);
                string umore = !string.IsNullOrEmpty(line.mood) ? line.mood : UmoreDaNota(line.nota);
                m_sceneAgisce.Clear();
                if (line.actions != null)
                    foreach (var a in line.actions) DoAction(a);
                if (sp != null && m_sceneWalk.TryGetValue(sp, out var arrivo) && !m_sceneAndatura.ContainsKey(sp))   // cammina col suo umore
                    CamminaCome(sp, Andature.DaUmore(umore) ?? sp.Andatura, arrivo);

                Ped ls = last != null && last != sp && !last.IsDead ? last : null;
                if (ls == null) ls = sp == player ? NearestCast(player) : player;

                foreach (var g in m_sceneGesto.Keys.ToList())
                {
                    if (g == sp) continue;
                    if (!cine) SmettiGesto(g);
                    else if (g != ls && LiberoDiMuoversi(g, false)) AscoltaColCorpo(g, umore);   // chi ha già parlato resta ad ascoltare
                }
                if (LiberoDiMuoversi(sp, true) && (cine || sp != player || player.Movement == Vector3.zero)) ParlaColCorpo(sp, line, umore, sp == last);
                if (cine && LiberoDiMuoversi(ls, false)) AscoltaColCorpo(ls, umore);

                onDialogue(line);
                float d = line.Durata;
                if (Norm(line.nota).Contains("pausa")) d += 0.8f;
                var faccia = Faccia.Of(sp);
                if (faccia != null) { faccia.Umore(umore); faccia.Parla(line.text, d); }
                string shot = !string.IsNullOrEmpty(line.shot) ? line.shot : shotN == 0 ? "campo" : shotN % 2 == 1 ? "spalle" : "primo";
                shotN++;
                if (cine && side == 0f && sp != null && ls != null)   // resta dallo stesso lato per tutta la scena
                {
                    Vector3 ax = Flat(ls.transform.position - sp.transform.position);
                    side = Vector3.Dot(Vector3.Cross(Vector3.up, ax), cam.transform.position - sp.transform.position) >= 0f ? 1f : -1f;
                }

                float t0 = Time.time;
                string cenno = cine ? CennoDiChiAscolta(line, umore, ls, n + 1 < s.lines.Count ? s.lines[n + 1] : null) : null;
                float cennoA = t0 + d * Random.Range(0.45f, 0.7f);
                while (Time.time < t0 + d && !m_skipRequested)
                {
                    if (cenno != null && Time.time > cennoA)
                    {
                        if (LiberoDiMuoversi(ls, false)) FaiMossa(ls, Gesti.Scegli("mossa", cenno, ls.Donna), Gesti.ComeAscolta(ls));
                        cenno = null;
                    }
                    SeguiGesti();
                    if (CheckFail()) { EndScene(cam, fov); yield break; }
                    var auto = player != null ? player.CurrentVehicle : null;
                    if (inAuto && ((auto != null && auto.LastCrash > t0) || (serveAuto && auto == null)))
                    {
                        // botta o sei sceso: chi parla si zittisce; quando guidi di nuovo tranquillo ridice la battuta interrotta
                        if (sp != null) sp.IsTalking = false;
                        if (faccia != null) faccia.Zitto();
                        onDialogueEnd();
                        while (true)
                        {
                            if (CheckFail()) { EndScene(cam, fov); yield break; }
                            auto = player.CurrentVehicle;
                            if (!(serveAuto && auto == null) && (auto == null || Time.time > auto.LastCrash + 2.5f)) break;
                            yield return null;
                        }
                        onDialogue(line);
                        if (faccia != null) faccia.Parla(line.text, d);
                        t0 = Time.time;
                        continue;
                    }
                    StepWalkers();
                    Face(sp, ls);
                    Face(ls, sp);
                    if (cine) Frame(cam, shot, sp, ls, side == 0f ? 1f : side, (Time.time - t0) / d);
                    yield return null;
                }
                if (sp != null) sp.IsTalking = false;
                if (faccia != null) faccia.Zitto();
                if (sp != null) last = sp;
            }
            if (telefonoInMano && player != null && !player.IsInVehicle) player.Gesto("A piedi");
            // chi sta ancora camminando finisce la strada (al massimo 3 s) con la telecamera ferma sull'ultima inquadratura
            float stop = Time.time + 3f;
            while (m_sceneWalk.Count > 0 && Time.time < stop)
            {
                if (CheckFail()) break;
                StepWalkers();
                yield return null;
            }
            EndScene(cam, fov);
        }

        void EndScene(Camera cam, float fov)
        {
            foreach (var p in m_sceneWalk.Keys) if (p != null) p.Movement = Vector3.zero;
            SmettonoTutti();
            if (ActiveMission?.cast != null)
                foreach (var c in ActiveMission.cast) { var f = Faccia.Of(Actor(c.tag)); if (f != null) f.Umore(null); }
            var fu = Faccia.Of(m_playerPed); if (fu != null) fu.Umore(null);
            m_sceneWalk.Clear();
            RidaiAndature();
            if (cam != null) cam.fieldOfView = fov;
            PlayerController.CutsceneActive = false;
            onDialogueEnd();
        }

        void RidaiAndature()
        {
            foreach (var kv in m_sceneAndatura) if (kv.Key != null) kv.Key.Andatura = kv.Value;
            m_sceneAndatura.Clear();
        }

        void CambiaAndatura(Ped p, Andatura a)
        {
            if (!m_sceneAndatura.ContainsKey(p)) m_sceneAndatura[p] = p.Andatura;
            p.Andatura = a;
        }

        /// <summary>Cammina così solo se arriva in tempo: chi ha un passo lento e tanta strada va come tutti, se no alla battuta dopo è ancora lontano.</summary>
        void CamminaCome(Ped p, Andatura a, Vector3 dove)
        {
            if (a != null && a.velocita < 1.2f && Flat(dove - p.transform.position).magnitude > a.velocita * 6f) a = null;
            if (a != p.Andatura) CambiaAndatura(p, a);
        }

        Ped NearestCast(Ped from)
        {
            Ped best = null;
            float bd = 30f * 30f;
            if (ActiveMission?.cast == null) return null;
            foreach (var c in ActiveMission.cast)
            {
                var p = Actor(c.tag);
                if (p == null || p == from || p.IsDead) continue;
                float d = (p.transform.position - from.transform.position).sqrMagnitude;
                if (d < bd) { bd = d; best = p; }
            }
            return best;
        }

        /// <summary>Le azioni valgono per tutti i personaggi del tag (i due esattori camminano insieme, un po' sfalsati).</summary>
        void DoAction(SceneAction a)
        {
            if (a.who == Looks.PlayerName || a.who == "player" || !m_tagged.TryGetValue(a.who ?? "", out var list)) { DoAction(a, Actor(a.who), 0); return; }
            int i = 0;
            foreach (var go in list)
            {
                var p = go != null ? go.GetComponent<Ped>() : null;
                if (p != null) DoAction(a, p, i++);
            }
        }

        void DoAction(SceneAction a, Ped p, int i)
        {
            if (p == null || p.IsDead) return;
            var t = Actor(a.target);
            if (!string.IsNullOrEmpty(a.andatura)) CambiaAndatura(p, Andature.Trova(a.andatura));
            if (a.act != "guarda" && a.act != "andatura") m_sceneAgisce.Add(p);
            switch (a.act)
            {
                case "andatura": break;
                case "cammina":
                case "corri":
                    Vector3 dest;
                    if (!string.IsNullOrEmpty(a.poi) && SalentoWorld.Instance.TryGetPoi(a.poi, out var poi, out _))
                        dest = poi + new Vector3(a.offset.x, 0, a.offset.y);
                    else if (t != null)
                        dest = t.transform.position + Flat(p.transform.position - t.transform.position).normalized * 1.1f;
                    else dest = p.transform.position + new Vector3(a.offset.x, 0, a.offset.y);
                    if (i > 0)   // il secondo e il terzo si mettono di fianco al primo
                    {
                        Vector3 dir = Flat(dest - p.transform.position).normalized;
                        dest += Vector3.Cross(Vector3.up, dir) * (i % 2 == 1 ? 1.1f : -1.1f) * ((i + 1) / 2) - dir * 0.4f;
                    }
                    m_sceneWalk[p] = dest;
                    p.IsRunOn = a.act == "corri";
                    p.IsWalkOn = a.act == "cammina";
                    if (!m_sceneAndatura.ContainsKey(p)) CamminaCome(p, p.Andatura, dest);
                    m_scenePosa.Remove(p);
                    SmettiGesto(p);
                    break;
                case "guarda":
                    if (t != null) Face(p, t, 720f);
                    break;
                case "colpisci":
                case "calcia":
                    if (t != null) StartCoroutine(Hit(p, t, a.act == "calcia" ? "Calcio" : "Gancio"));
                    break;
                case "spara":
                    p.ArmaVia = false;
                    if (a.weapon > 0) p.Weapon = a.weapon;
                    p.Fire(t != null ? t.transform.position + Vector3.up * t.AltezzaMira - (p.transform.position + Vector3.up * p.AltezzaArma) : p.transform.forward + Vector3.up * 0.8f);
                    break;
                case "arma":
                    p.ArmaVia = false;
                    p.Weapon = a.weapon;
                    break;
                case "sale":
                    var go = FirstTagged(a.target);
                    var car = go != null ? go.GetComponent<Car>() : null;
                    if (car != null) { if (p == m_playerPed) p.EnterVehicleAnimated(car); else p.EnterVehicle(car); }
                    break;
                case "scende":
                    p.ExitVehicle();
                    break;
                default:   // uno stato del controller: Fuma, Telefono, Braccia, Guarda, Riparati, Atterrato...
                    string stato = Gesti.Per(a.act, p.Donna);
                    p.Gesto(stato);
                    m_sceneGesto.Remove(p);
                    m_scenePoi.Remove(p);
                    if (RestaInPosa(stato)) m_scenePosa[p] = stato;
                    break;
            }
        }

        IEnumerator Hit(Ped p, Ped t, string mossa)
        {
            m_sceneAgisce.Add(t);                                     // chi le prende non si mette ad ascoltare
            foreach (var x in new[] { p, t }) { m_sceneGesto.Remove(x); m_scenePoi.Remove(x); m_scenePosa.Remove(x); }
            Face(p, t, 9999f);
            p.Gesto(mossa, 0.6f);
            yield return new WaitForSeconds(0.35f);
            if (t != null && !t.IsDead) t.Abbatti();
        }

        void StepWalkers()
        {
            foreach (var p in m_sceneWalk.Keys.ToList())
            {
                if (p == null || p.IsDead) { m_sceneWalk.Remove(p); continue; }
                Vector3 to = Flat(m_sceneWalk[p] - p.transform.position);
                if (to.magnitude < 0.5f)
                {
                    p.Movement = Vector3.zero;
                    m_sceneWalk.Remove(p);
                    continue;
                }
                p.Movement = to.magnitude > 6f ? p.PathDirection(m_sceneWalk[p]) : to.normalized;
            }
        }

        void Face(Ped p, Ped t, float degPerSec = 300f)
        {
            if (p == null || t == null || p == t || p.IsInVehicle || m_sceneWalk.ContainsKey(p)) return;
            Vector3 to = Flat(t.transform.position - p.transform.position);
            if (to.sqrMagnitude < 0.01f) return;
            p.transform.rotation = Quaternion.RotateTowards(p.transform.rotation, Quaternion.LookRotation(to), degPerSec * Time.deltaTime);
        }

        static Vector3 Head(Ped p) => p.IsInVehicle && p.CurrentVehicle != null && !p.CurrentVehicle.ShowsDriver
            ? p.CurrentVehicle.transform.position + Vector3.up * 1.2f
            : p.transform.position + Vector3.up * 1.55f;

        /// <summary>Inquadratura della battuta, ricalcolata ogni fotogramma (chi parla può camminare); k 0..1 = carrellata lenta.</summary>
        static void Frame(Camera cam, string shot, Ped sp, Ped ls, float side, float k)
        {
            Ped a = sp != null ? sp : ls;
            if (a == null) return;
            Ped b = ls != null && ls != a ? ls : null;
            Vector3 ha = Head(a), hb = b != null ? Head(b) : ha + a.transform.forward * 1.5f;
            Vector3 ax = Flat(hb - ha);
            if (ax.sqrMagnitude < 0.01f) ax = a.transform.forward;
            Vector3 dir = ax.normalized, sideV = Vector3.Cross(Vector3.up, dir) * side;
            Vector3 pos, look;
            float fov;
            switch (shot)
            {
                case "spalle":   // dietro la spalla di chi ascolta, verso chi parla
                    pos = hb + dir * 1.0f + sideV * 0.55f + Vector3.up * 0.12f;
                    look = ha - Vector3.up * 0.08f;
                    fov = 42f;
                    break;
                case "primo":    // primo piano di chi parla, un po' di lato
                    pos = ha + dir * 1.45f + sideV * 0.6f;
                    look = ha - Vector3.up * 0.05f;
                    fov = 36f;
                    break;
                case "alto":     // dall'alto, per le scene di gruppo
                    pos = (ha + hb) * 0.5f + sideV * 4f - dir * 2f + Vector3.up * 4.5f;
                    look = (ha + hb) * 0.5f - Vector3.up * 1f;
                    fov = 50f;
                    break;
                default:         // campo: tutti e due di lato
                    float dist = Mathf.Max(2.8f, ax.magnitude * 1.1f + 1.6f);
                    pos = (ha + hb) * 0.5f + sideV * dist + Vector3.up * 0.25f;
                    look = (ha + hb) * 0.5f - Vector3.up * 0.25f;
                    fov = 48f;
                    break;
            }
            Vector3 fwd = (look - pos).normalized;
            pos += fwd * (Mathf.SmoothStep(0f, 1f, k) * 0.4f) + sideV * (k * 0.25f);   // carrellata piano verso i personaggi
            // niente telecamera dentro i muri: se c'è qualcosa tra la testa e la telecamera si mette davanti
            Vector3 back = pos - look;
            if (Physics.SphereCast(look, 0.2f, back.normalized, out var hit, back.magnitude, ~0, QueryTriggerInteraction.Ignore)
                && hit.collider.GetComponentInParent<Ped>() == null)
                pos = look + back.normalized * Mathf.Max(0.6f, hit.distance - 0.1f);
            cam.transform.SetPositionAndRotation(pos, Quaternion.LookRotation(look - pos));
            cam.fieldOfView = fov;
        }

    }
}
