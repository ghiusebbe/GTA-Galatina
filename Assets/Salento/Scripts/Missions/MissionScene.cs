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
    /// chi parla gesticola, chi ascolta si gira, e le "actions" di ogni battuta fanno camminare, fumare, picchiare, salire in auto.
    /// Chi parla si trova col "cast" della missione (nome -> tag); "Uccio" è sempre il giocatore.
    /// </summary>
    public partial class MissionManager
    {
        readonly Dictionary<Ped, Vector3> m_sceneWalk = new Dictionary<Ped, Vector3>();
        readonly HashSet<Ped> m_sceneGesture = new HashSet<Ped>();

        Ped Actor(string who)
        {
            if (string.IsNullOrEmpty(who)) return null;
            if (who == "player" || who == "Uccio") return m_playerPed;
            var go = FirstTagged(who);
            return go != null ? go.GetComponent<Ped>() : null;
        }

        Ped SpeakerPed(string name)
        {
            if (name == "Uccio") return m_playerPed;
            var cast = ActiveMission != null ? ActiveMission.cast : null;
            if (cast != null)
                foreach (var c in cast)
                    if (c.name == name) return Actor(c.tag);
            return null;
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
                return p != null && p != player && !p.IsDead && (p.transform.position - player.transform.position).sqrMagnitude < 40f * 40f;
            });
            if (cine)
            {
                PlayerController.CutsceneActive = true;
                player.Movement = Vector3.zero;
                player.Heading = Vector3.zero;
                player.IsRunOn = false;
            }
            m_sceneWalk.Clear();
            m_sceneGesture.Clear();
            float fov = cam != null ? cam.fieldOfView : 60f;
            float side = 0f;
            Ped last = null;
            int shotN = 0;

            foreach (var line in s.lines)
            {
                m_skipRequested = false;
                var sp = SpeakerPed(line.speaker);
                if (line.actions != null)
                    foreach (var a in line.actions) DoAction(a);

                Ped ls = last != null && last != sp && !last.IsDead ? last : null;
                if (ls == null) ls = sp == player ? NearestCast(player) : player;

                foreach (var g in m_sceneGesture.ToList())
                    if (g != sp && g != null) { g.Gesto("A piedi"); m_sceneGesture.Remove(g); }
                bool agisce = line.actions != null && line.actions.Exists(x => x.act != "guarda" && (Actor(x.who) == sp || (x.who != null && m_tagged.TryGetValue(x.who, out var l) && sp != null && l.Contains(sp.gameObject))));
                if (sp != null && !agisce && !m_sceneWalk.ContainsKey(sp) && !sp.IsInVehicle)
                {
                    string corpo = CorpoDi(line.mood);
                    if (corpo != null) { sp.Gesto(corpo); m_sceneGesture.Add(sp); }
                    else if (Random.value < 0.5f) { sp.Gesto("Gesticola"); m_sceneGesture.Add(sp); }
                    else sp.IsTalking = true;
                }

                onDialogue(line);
                float d = line.duration > 0 ? line.duration : Mathf.Clamp(2f + line.text.Length * 0.055f, 2.5f, 9f);
                var faccia = Faccia.Of(sp);
                if (faccia != null) { faccia.Umore(line.mood); faccia.Parla(line.text, d); }
                string shot = !string.IsNullOrEmpty(line.shot) ? line.shot : shotN == 0 ? "campo" : shotN % 2 == 1 ? "spalle" : "primo";
                shotN++;
                if (cine && side == 0f && sp != null && ls != null)   // resta dallo stesso lato per tutta la scena
                {
                    Vector3 ax = Flat(ls.transform.position - sp.transform.position);
                    side = Vector3.Dot(Vector3.Cross(Vector3.up, ax), cam.transform.position - sp.transform.position) >= 0f ? 1f : -1f;
                }

                float t0 = Time.time;
                while (Time.time < t0 + d && !m_skipRequested)
                {
                    if (CheckFail()) { EndScene(cam, fov); yield break; }
                    StepWalkers();
                    Face(sp, ls);
                    Face(ls, sp);
                    if (cine) { Frame(cam, shot, sp, ls, side == 0f ? 1f : side, (Time.time - t0) / d); Luce(cam, sp != null ? sp : ls); }
                    yield return null;
                }
                if (sp != null) sp.IsTalking = false;
                if (faccia != null) faccia.Zitto();
                if (sp != null) last = sp;
            }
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

        /// <summary>Il corpo dell'umore: chi è arrabbiato punta il dito, chi è triste abbassa la testa...</summary>
        static string CorpoDi(string umore)
        {
            switch (umore)
            {
                case "arrabbiato": return "Arrabbiato";
                case "triste": return "Triste";
                case "disperato": return "Disperato";
                case "felice": return Random.value < 0.5f ? "Ride" : "Gesticola";
                case "sorpreso": return "Sorpreso";
                case "paura": return "Implora";
                case "disgusto": return "No";
                case "boh": return "Spallucce";
                default: return null;
            }
        }

        void EndScene(Camera cam, float fov)
        {
            foreach (var p in m_sceneWalk.Keys) if (p != null) p.Movement = Vector3.zero;
            foreach (var g in m_sceneGesture) if (g != null) g.Gesto("A piedi");
            if (ActiveMission?.cast != null)
                foreach (var c in ActiveMission.cast) { var f = Faccia.Of(Actor(c.tag)); if (f != null) f.Umore(null); }
            var fu = Faccia.Of(m_playerPed); if (fu != null) fu.Umore(null);
            m_sceneWalk.Clear();
            m_sceneGesture.Clear();
            if (cam != null) cam.fieldOfView = fov;
            if (s_key != null) s_key.enabled = false;
            PlayerController.CutsceneActive = false;
            onDialogueEnd();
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
            if (a.who == "Uccio" || a.who == "player" || !m_tagged.TryGetValue(a.who ?? "", out var list)) { DoAction(a, Actor(a.who), 0); return; }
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
            switch (a.act)
            {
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
                    if (m_sceneGesture.Remove(p)) p.Gesto("A piedi");
                    break;
                case "guarda":
                    if (t != null) Face(p, t, 720f);
                    break;
                case "colpisci":
                case "calcia":
                    if (t != null) StartCoroutine(Hit(p, t, a.act == "calcia" ? "Calcio" : "Gancio"));
                    break;
                case "spara":
                    if (a.weapon > 0) p.Weapon = a.weapon;
                    p.Fire(t != null ? t.transform.position + Vector3.up * 1.2f - (p.transform.position + Vector3.up * 1.38f) : p.transform.forward + Vector3.up * 0.8f);
                    break;
                case "arma":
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
                    p.Gesto(a.act);
                    break;
            }
        }

        IEnumerator Hit(Ped p, Ped t, string mossa)
        {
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
        static Light s_key;

        /// <summary>Luce da set sul viso di chi parla: arriva dall'alto e di lato rispetto alla telecamera, come un riflettore
        /// morbido, così le facce si leggono anche di sera. Niente ombre, tocca solo chi è a pochi metri.</summary>
        static void Luce(Camera cam, Ped a)
        {
            if (a == null) return;
            if (s_key == null)
            {
                s_key = new GameObject("LuceScena").AddComponent<Light>();
                s_key.type = LightType.Spot;
                s_key.spotAngle = 32f;
                s_key.range = 9f;
                s_key.shadows = LightShadows.None;
                s_key.renderMode = LightRenderMode.ForcePixel;
                s_key.color = new Color(1f, 0.92f, 0.82f);
            }
            Vector3 h = Head(a);
            Vector3 dal = cam.transform.position + cam.transform.right * 0.8f + Vector3.up * 0.7f;
            Vector3 dir = h - dal;
            if (dir.sqrMagnitude > 16f) dal = h - dir.normalized * 4f;   // la telecamera lontana (campo) non deve illuminare la strada
            s_key.transform.SetPositionAndRotation(dal, Quaternion.LookRotation(h - dal));
            // più forte quando è buio: di giorno basta un tocco
            var sole = RenderSettings.sun;
            float giorno = sole != null && sole.enabled ? Mathf.Clamp01(sole.intensity) : 0f;
            s_key.intensity = Mathf.Lerp(1.6f, 0.5f, giorno);
            s_key.enabled = true;
        }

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
